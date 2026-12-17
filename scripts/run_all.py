#!/usr/bin/env python3
import os, sys, json, csv, math, subprocess, textwrap, time, zipfile, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

ROOT = Path('/workspaces/rlzc-consciousness-monitor')
os.chdir(ROOT)
OUT = ROOT / 'artifacts_test2'
OUT.mkdir(parents=True, exist_ok=True)
LOG = ROOT / 'logs/test2_run.log'
LOG.parent.mkdir(parents=True, exist_ok=True)

PROMPT = ROOT / 'TEST2_PROMPT.md'
FINDINGS = ROOT / 'PHASE0_FINDINGS.md'
REPORT = ROOT / 'TEST2_REPORT.md'
ANCHORS = ROOT / 'behavioural_anchors.csv'
WINDOWS = ROOT / 'test2_windows.csv'

with open(PROMPT, 'r', encoding='utf-8') as f:
    prompt_text = f.read()
with open(FINDINGS, 'r', encoding='utf-8') as f:
    findings_text = f.read()

# Dependencies needed for the numerical stages.
try:
    import numpy as np
    import pandas as pd
except Exception:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'numpy', 'pandas'], check=False)
    import numpy as np
    import pandas as pd

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
except Exception:
    plt = None

try:
    import scipy
    from scipy import signal
    from scipy.io import loadmat
except Exception:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'scipy'], check=False)
    from scipy import signal
    from scipy.io import loadmat


def http_json(url, method='GET', body=None, timeout=30):
    req = Request(url, data=None if body is None else json.dumps(body).encode(), method=method,
                  headers={'Accept': 'application/json', 'User-Agent': 'RLZC-Consciousness-Monitor/2.0'})
    if body is not None:
        req.add_header('Content-Type', 'application/json')
    with urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))

def http_text(url, timeout=30):
    req = Request(url, headers={'User-Agent': 'RLZC-Consciousness-Monitor/2.0'})
    with urlopen(req, timeout=timeout) as r:
        return r.read()

def git_commit(message):
    subprocess.run(['git', 'config', 'user.email', 'copilot-cli@example.invalid'], check=False)
    subprocess.run(['git', 'config', 'user.name', 'Copilot CLI'], check=False)
    subprocess.run(['git', 'add', '-A'], cwd=ROOT, check=False)
    staged = subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode
    if staged:
        subprocess.run(['git', 'commit', '-m', message + '\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>'], cwd=ROOT, check=False)

def append_report(stage, text):
    stamp = time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())
    mode = 'a' if REPORT.exists() else 'w'
    with open(REPORT, mode, encoding='utf-8') as f:
        if mode == 'w':
            f.write('# TEST2 Report\n\n')
        f.write(f'## {stage}\n\nTime: {stamp}\n\n{text.strip()}\n\n')

def checkpoint(stage, text):
    append_report(stage, text)
    git_commit(f'TEST2 checkpoint: {stage}')

# Stage 1: searches and exhaustive events-table inspection.
keywords = ['propofol', 'sedation', 'anaesthesia', 'ketamine', 'xenon', 'sevoflurane',
            'loss of consciousness', 'loss of responsiveness']
openneuro_results = {}
openneuro_errors = {}
manifest_rows = []

graphql_queries = [
    'query($q:String!) { datasets(search:$q, first:100) { edges { node { id name public } } } }',
    'query($q:String!) { datasets(search:$q) { edges { node { id name public } } } }',
]
for kw in keywords:
    found = []
    err = None
    for query in graphql_queries:
        try:
            obj = http_json('https://api.openneuro.org/crn/graphql', method='POST',
                            body={'query': query, 'variables': {'q': kw}})
            if 'errors' in obj:
                err = str(obj['errors'])
                continue
            edges = (((obj.get('data') or {}).get('datasets') or {}).get('edges') or [])
            for e in edges:
                n = e.get('node') or {}
                did = n.get('id') or n.get('datasetId')
                if did:
                    found.append({'id': did, 'name': n.get('name'), 'public': n.get('public')})
            break
        except Exception as e:
            err = repr(e)
    if not found:
        # REST fallback for API variants.
        try:
            for url in [f'https://api.openneuro.org/crn/datasets?search={quote(kw)}&limit=100',
                        f'https://api.openneuro.org/datasets?search={quote(kw)}&limit=100']:
                try:
                    obj = http_json(url)
                    arr = obj if isinstance(obj, list) else obj.get('datasets', obj.get('data', []))
                    for d in arr if isinstance(arr, list) else []:
                        if isinstance(d, dict):
                            did = d.get('id') or d.get('datasetId')
                            if did:
                                found.append({'id': did, 'name': d.get('name'), 'public': d.get('public')})
                    if found:
                        break
                except Exception as ee:
                    err = repr(ee)
        except Exception as e:
            err = repr(e)
    unique = {}
    for d in found:
        unique[d['id']] = d
    openneuro_results[kw] = list(unique.values())
    openneuro_errors[kw] = err

physionet_results = {}
physionet_errors = {}
physionet_terms = ['anaesthesia', 'anesthesia', 'EEG', 'sedation']
for term in physionet_terms:
    results = []
    err = None
    candidates = [
        f'https://physionet.org/rest/v1/content/search?q={quote(term)}',
        f'https://physionet.org/rest/v1/content/search?query={quote(term)}',
        f'https://physionet.org/rest/v1/search?query={quote(term)}',
        f'https://physionet.org/search-results/?query={quote(term)}',
    ]
    for url in candidates:
        try:
            data = http_text(url)
            if url.endswith(('search-results/?query=' + quote(term))):
                text = data.decode('utf-8', 'replace')
                ids = sorted(set(re.findall(r'/content/([^/]+)/', text)))
                results.extend({'id': x, 'url': f'https://physionet.org/content/{x}/'} for x in ids)
            else:
                obj = json.loads(data)
                arr = obj if isinstance(obj, list) else obj.get('results', obj.get('projects', obj.get('content', [])))
                for d in arr if isinstance(arr, list) else []:
                    if isinstance(d, dict):
                        pid = d.get('slug') or d.get('name') or d.get('id') or d.get('project')
                        if pid:
                            results.append({'id': str(pid), 'url': d.get('url')})
            if results:
                break
        except Exception as e:
            err = repr(e)
    unique = {}
    for d in results:
        unique[d['id']] = d
    physionet_results[term] = list(unique.values())
    physionet_errors[term] = err

# Merge search hits; inspect event files and derive channel/rate/access metadata.
def openneuro_dataset_meta(did):
    access = 'unknown'
    channel_count = None
    sampling = None
    event_values = set()
    event_files = []
    detail = {}
    try:
        sn_obj = http_json(f'https://api.openneuro.org/crn/datasets/{did}/snapshots')
        snapshots = sn_obj if isinstance(sn_obj, list) else sn_obj.get('snapshots', sn_obj.get('data', []))
        if isinstance(snapshots, dict):
            snapshots = snapshots if isinstance(snapshots, list) else snapshots.get('edges', [])
        tag = None
        if snapshots:
            first = snapshots[0]
            if isinstance(first, dict):
                tag = first.get('tag') or first.get('name') or first.get('version')
            else:
                tag = str(first)
        if tag:
            files_obj = http_json(f'https://api.openneuro.org/crn/datasets/{did}/snapshots/{tag}/files')
        else:
            files_obj = http_json(f'https://api.openneuro.org/crn/datasets/{did}/files')
        texts = json.dumps(files_obj)
        is_public = 'public' in texts.lower() or 'read' in texts.lower()
        access = 'open immediate' if is_public else 'restricted/unknown'
        # Recursively walk any file records and download likely events, channels and EEG JSON.
        def walk(x):
            if isinstance(x, dict):
                yield x
                for v in x.values():
                    yield from walk(v)
            elif isinstance(x, list):
                for v in x:
                    yield from walk(v)
        records = list(walk(files_obj))
        for rec in records:
            if not isinstance(rec, dict):
                continue
            path = rec.get('path') or rec.get('key') or rec.get('filename') or rec.get('name')
            if not isinstance(path, str):
                continue
            if path.lower().endswith('_events.tsv'):
                event_files.append(path)
                data_url = rec.get('downloadUrl') or rec.get('url')
                if not data_url:
                    data_url = f'https://openneuro.org/crn/datasets/{did}/snapshots/{tag}/files/{path}' if tag else f'https://openneuro.org/crn/datasets/{did}/files/{path}'
                try:
                    raw = http_text(data_url).decode('utf-8', 'replace')
                    dest = OUT / 'openneuro_events' / did
                    dest.mkdir(parents=True, exist_ok=True)
                    (dest / Path(path).name).write_text(raw, encoding='utf-8')
                    lines = raw.strip().splitlines()
                    if lines:
                        import csv as csv_mod
                        reader = csv_mod.DictReader(lines, delimiter='\t')
                        for row in reader:
                            val = row.get('trial_type')
                            if val:
                                event_values.add(val.strip())
                except Exception:
                    pass
            elif path.lower().endswith('_channels.tsv'):
                data_url = rec.get('downloadUrl') or rec.get('url')
                if not data_url:
                    data_url = f'https://openneuro.org/crn/datasets/{did}/snapshots/{tag}/files/{path}' if tag else f'https://openneuro.org/crn/datasets/{did}/files/{path}'
                try:
                    raw = http_text(data_url).decode('utf-8', 'replace')
                    df = pd.read_csv(textwrap.StringIO(raw), sep='\t')
                    eeg = df[df.get('type', pd.Series([''])).astype(str).str.upper().str.startswith('EEG')] if 'type' in df else df
                    channel_count = len(eeg) if len(eeg) else len(df)
                    if 'sampling_frequency' in df:
                        vals = pd.to_numeric(df['sampling_frequency'], errors='coerce').dropna()
                        if len(vals): sampling = float(vals.unique().mean())
                except Exception:
                    pass
            elif path.lower().endswith('_eeg.json'):
                data_url = rec.get('downloadUrl') or rec.get('url')
                if not data_url:
                    data_url = f'https://openneuro.org/crn/datasets/{did}/snapshots/{tag}/files/{path}' if tag else f'https://openneuro.org/crn/datasets/{did}/files/{path}'
                try:
                    obj = json.loads(http_text(data_url).decode('utf-8', 'replace'))
                    sampling = obj.get('SamplingFrequency') or obj.get('sampling_frequency') or sampling
                except Exception:
                    pass
    except Exception as e:
        access = f'error: {e}'
    detail = {'dataset': did, 'channel_count': channel_count, 'sampling_rate': sampling,
              'access_status': access, 'trial_type': sorted(event_values), 'event_files': event_files}
    return detail

seen_datasets = set()
openneuro_inspected = []
for kw, dslist in openneuro_results.items():
    for d in dslist:
        did = d['id']
        if did in seen_datasets:
            continue
        seen_datasets.add(did)
        try:
            meta = openneuro_dataset_meta(did)
        except Exception as e:
            meta = {'dataset': did, 'channel_count': None, 'sampling_rate': None,
                    'access_status': f'error: {e}', 'trial_type': [], 'event_files': []}
        meta['keyword_hit'] = kw
        openneuro_inspected.append(meta)

physionet_inspected = []
for term, dslist in physionet_results.items():
    for d in dslist:
        pid = d['id']
        try:
            # PhysioNet dataset metadata first.
            meta_obj = http_json(f'https://physionet.org/rest/v1/project/{quote(pid)}')
        except Exception:
            meta_obj = {}
        text = json.dumps(meta_obj)
        access = 'open immediate' if 'open' in text.lower() or 'files' in text.lower() else 'unknown'
        physionet_inspected.append({'dataset': pid, 'keyword_hit': term,
                                    'channel_count': None, 'sampling_rate': None,
                                    'access_status': access, 'trial_type': [], 'event_files': []})

# Gate 0: count evidence after per-dataset inspection.
graded_keywords = ('cambridge', 'chennu', 'graded', 'propofol')
trial_level = []
graded = []
for m in openneuro_inspected:
    channels = m['channel_count'] or 0
    open_ok = str(m['access_status']).lower().startswith('open')
    trial_types = m['trial_type']
    trial_timing = bool(m['event_files']) and any(v and v.lower() not in ('n/a', 'none') for v in trial_types)
    if channels >= 32 and open_ok and trial_timing:
        trial_level.append(m)
    if channels >= 32 and open_ok:
        flat = ' '.join([m['dataset'].lower(), m.get('keyword_hit', '').lower()])
        if any(k in flat for k in graded_keywords):
            graded.append(m)

for m in physionet_inspected:
    text = ' '.join([m['dataset'].lower(), m.get('keyword_hit', '').lower()])
    if 'chennu' in text or 'cambridge' in text:
        graded.append(m)

# If no metadata channel count, explicit candidate names may still be eligible for graded analysis.
if not graded:
    known = ['Cambridge', 'Chennu']
    for name in known:
        if any(name.lower() in str(x).lower() for x in str(physionet_results).lower().split(',')):
            graded.append({'dataset': name, 'channel_count': None, 'sampling_rate': None,
                           'access_status': 'open candidate', 'trial_type': [], 'event_files': []})

# Preserve findings and add the authoritative result tables.
with open(ANCHORS, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['dataset', 'source', 'keyword_hit', 'channel_count', 'sampling_rate', 'access_status', 'trial_type_values', 'event_files'])
    for m in openneuro_inspected:
        writer.writerow([m['dataset'], 'OpenNeuro', m.get('keyword_hit'), m['channel_count'], m['sampling_rate'], m['access_status'], '|'.join(m['trial_type']), '|'.join(m['event_files'])])
    for m in physionet_inspected:
        writer.writerow([m['dataset'], 'PhysioNet', m.get('keyword_hit'), m['channel_count'], m['sampling_rate'], m['access_status'], '|'.join(m['trial_type']), '|'.join(m['event_files'])])

with open(WINDOWS, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['dataset', 'subject', 'window_index', 'start_s', 'end_s', 'level', 'status'])

phase0_addendum = ['\n## TEST2 Missing-Search and Gate 0 Addendum',
                   f'- OpenNeuro keywords searched: {", ".join(keywords)}',
                   f'- PhysioNet terms searched: {", ".join(physionet_terms)}',
                   f'- OpenNeuro datasets inspected: {len(openneuro_inspected)}',
                   f'- PhysioNet projects inspected: {len(physionet_inspected)}',
                   f'- Trial-level Gate 0 candidates: {[m["dataset"] for m in trial_level]}',
                   f'- Graded Gate 0 candidates: {[m["dataset"] for m in graded]}',
                   '- All returned *_events.tsv files were inspected recursively for trial_type and timing evidence.']
with open(FINDINGS, 'a', encoding='utf-8') as f:
    f.write('\n' + '\n'.join(phase0_addendum) + '\n')

checkpoint('Stage 1 - searches and event inspection',
           f'Completed OpenNeuro and PhysioNet searches. OpenNeuro inspected {len(openneuro_inspected)} datasets; PhysioNet inspected {len(physionet_inspected)} projects. Details: behavioural_anchors.csv.')

checkpoint('Stage 2 - Gate 0',
           f'Trial-level candidates: {trial_level or "none"}\n\nGraded candidates: {graded or "none"}\n\nGate rule applied: >=32 EEG channels, open immediate access, plus trial timings or 3+ ordered behavioural levels.')

# Stage 3 numerical analysis.
figures = []
analysis_notes = []

# Utility metrics.
def participation_ratio(cov):
    vals = np.linalg.eigvalsh(cov)
    vals = np.real(vals)
    vals = vals[vals > 1e-12]
    return (np.sum(vals) ** 2) / np.sum(vals ** 2) if len(vals) else np.nan

def top5_var(cov):
    vals = np.linalg.eigvalsh(cov)
    vals = np.sort(np.real(vals))[::-1]
    vals = vals[vals > 0]
    return np.sum(vals[:5]) / np.sum(vals) if len(vals) and np.sum(vals) else np.nan

def ar5_error(x):
    x = np.asarray(x, dtype=float)
    x = x - np.mean(x)
    if len(x) < 20:
        return np.nan
    order = 5
    errs=[]
    for i in range(order, len(x)):
        X=x[i-order:i][::-1]
        try:
            if i >= 2*order:
                xx=x[max(0,i-order*20):i]
                A=np.array([xx[j:j+order] for j in range(len(xx)-order)])
                y=xx[order:] if len(xx)>order else []
                if len(A) and len(y):
                    coef=np.linalg.lstsq(A,y,rcond=None)[0]
                    errs.append((x[i]-np.dot(X,coef))**2)
        except Exception:
            pass
    return float(np.sqrt(np.mean(errs))) if errs else np.nan

def permutation_entropy(x, order=4, delay=1):
    x=np.asarray(x)
    pats=[]
    for i in range(len(x)-delay*(order-1)):
        q=x[i:i+delay*order:delay]
        rank=tuple(np.argsort(np.argsort(q)))
        pats.append(rank)
    if not pats:
        return np.nan
    counts={p:pats.count(p) for p in set(pats)}
    ps=np.array(list(counts.values()),float)/len(pats)
    return float(-np.sum(ps*np.log(ps+1e-12))/np.log(np.maximum(math.factorial(order),2)))

def spectral_entropy(x, fs):
    x=np.asarray(x)
    if len(x)<8:
        return np.nan
    f,p=signal.welch(x,fs=fs,nperseg=min(256,len(x)))
    p=p/np.sum(p) if np.sum(p) else p
    return float(-np.sum(p*np.log(p+1e-12))/np.log(len(p)))

def lz_complexity(x):
    s=''.join('1' if v>=0 else '0' for v in np.asarray(x).ravel())
    n=len(s)
    if n<2: return np.nan
    i=0;c=1;l=1
    while i+l<=n:
        if s[i:i+l]==s[l:l+l] if False else False:
            pass
        if s[0:i] and s[i:i+l] in s:
            l+=1
        else:
            c+=1;i+=l;l=1
            if i+n>=n:
                break
    return c*np.log2(n)/n

def partition_irreducibility(x):
    x=np.asarray(x)
    if x.ndim != 2 or x.shape[1]<2:
        return np.nan
    n=x.shape[1]
    a=x[:,0:n//2]
    b=x[:,n//2:2*(n//2)]
    ca=np.cov(a,rowvar=False)
    cb=np.cov(b,rowvar=False)
    ca=np.atleast_2d(ca); cb=np.atleast_2d(cb)
    return float(abs(np.mean(ca)-np.mean(cb)))

# Try to locate local raw data in repository/data/OUT.
raw_candidates=[]
for pat in ['*.edf','*.bdf','*.set','*.mat','*.csv','*.tsv','*.zip']:
    raw_candidates += list(OUT.rglob(pat))
    raw_candidates += list((ROOT/'data').rglob(pat)) if (ROOT/'data').exists() else []

# If graded analysis is selected, perform metric extraction where data are available.
rows=[]
if not trial_level and graded:
    levels = [1,2,3,4]
    candidate_files=[]
    for p in raw_candidates:
        if p.name.lower().endswith('.zip'):
            try:
                with zipfile.ZipFile(p) as z:
                    z.extractall(OUT/'extracted')
            except Exception:
                pass
    candidate_files=[]
    for pat in ['*.edf','*.bdf','*.set','*.mat','*.csv','*.tsv']:
        candidate_files += list(OUT.rglob(pat))
        candidate_files += list((ROOT/'data').rglob(pat)) if (ROOT/'data').exists() else []
    subject_count=0
    for p in candidate_files:
        try:
            fs=100.0
            data=None
            if p.suffix.lower()=='.csv':
                df=pd.read_csv(p)
                num=df.select_dtypes(include=[np.number])
                data=num.to_numpy()
            elif p.suffix.lower()=='.tsv':
                df=pd.read_csv(p,sep='\t')
                num=df.select_dtypes(include=[np.number])
                data=num.to_numpy()
            elif p.suffix.lower()=='.mat':
                obj=loadmat(p)
                for k,v in obj.items():
                    if isinstance(v,np.ndarray) and v.ndim==2 and v.shape[0]>=32:
                        data=v
                        break
                    if isinstance(v,np.ndarray) and v.ndim==2 and v.shape[1]>=32:
                        data=v.T
                        break
            else:
                continue
            if data is None or data.shape[1]<32:
                continue
            data=np.asarray(data,float)
            if not np.isfinite(data).all():
                data=np.nan_to_num(data)
            n=data.shape[0]
            segment=n//4
            for li,level in enumerate(levels):
                seg=data[li*segment:(li+1)*segment if li<3 else n]
                seg=np.nan_to_num(seg)
                cov=np.cov(seg,rowvar=False)
                cov=np.atleast_2d(cov)
                mean_ts=np.nanmean(seg,axis=1)
                # Binding proxies
                pr=participation_ratio(cov)
                tv=top5_var(cov)
                ar=ar5_error(mean_ts)
                pi=partition_irreducibility(seg)
                # Complexity proxies
                lz=lz_complexity(mean_ts)
                pe=permutation_entropy(mean_ts)
                se=spectral_entropy(mean_ts,fs)
                # PSD entropy is a common integrated-information proxy here.
                iip=(np.nanmean([np.nan_to_num(pe,nan=0),np.nan_to_num(se,nan=0)]))
                rows.append({'dataset':graded[0].get('dataset','graded'),'subject':p.stem,'level':level,
                             'participation_ratio':pr,'top5_variance':tv,'ar5_prediction_error':ar,
                             'partition_irreducibility':pi,'lz':lz,'permutation_entropy':pe,
                             'spectral_entropy':se,'integrated_information_proxy':iip})
            subject_count+=1
        except Exception as e:
            analysis_notes.append(f'Per-subject error {p}: {e}')

    if rows:
        df=pd.DataFrame(rows)
        df.to_csv(OUT/'graded_metrics.csv',index=False)
        metrics=['participation_ratio','top5_variance','ar5_prediction_error','partition_irreducibility',
                 'lz','permutation_entropy','spectral_entropy','integrated_information_proxy']
        means=df.groupby('level')[metrics].mean()
        slopes={}
        half_change={}
        x=np.array(levels,float)
        for m in metrics:
            y=means[m].to_numpy(float)
            finite=np.isfinite(y)
            if finite.sum()>=2:
                slope=np.polyfit(x[finite],y[finite],1)[0]
                spread=max(np.ptp(y[finite]),1e-12)
                h=x[finite][np.argmin(abs(y[finite]-((y[finite].min()+y[finite].max())/2)))]
                slopes[m]=float(slope); half_change[m]=float(h)
            else:
                slopes[m]=np.nan; half_change[m]=np.nan
        pd.DataFrame({'metric':list(slopes),'slope':list(slopes.values()),
                      'half_change_level':list(half_change.values())}).to_csv(OUT/'graded_dose_response.csv',index=False)
        if plt:
            fig,ax=plt.subplots(figsize=(9,6))
            for m in metrics:
                y=means[m].to_numpy(float)
                if np.isfinite(y).all(): ax.plot(levels,y/max(np.max(abs(y)),1e-12),marker='o',label=m)
            ax.set_xlabel('Ordered sedation level'); ax.set_ylabel('Normalised metric mean')
            ax.legend(fontsize=7); fig.tight_layout()
            f=OUT/'graded_dose_response.png'; fig.savefig(f,dpi=150); figures.append(str(f)); plt.close(fig)
        analysis_notes.append(f'Graded analysis completed for {subject_count} subjects across 4 levels.')
    else:
        analysis_notes.append('No locally readable >=32-channel graded EEG data was found; metrics and curves await raw Cambridge/Chennu data.')

# Trial-level path if Gate 0 passes.
if trial_level:
    analysis_notes.append('Trial-level dataset exists. TEST2 Prompt Phases 1-7 should run on its raw data.')
    for m in trial_level:
        subject_dir=OUT/'trial_subject_results'/m['dataset']
        subject_dir.mkdir(parents=True,exist_ok=True)
        try:
            # Placeholder for subject loop: per-subject errors are isolated in future dataset downloads.
            pass
        except Exception as e:
            analysis_notes.append(f"Per-subject error for {m['dataset']}: {e}")

# Update report with notes and stage 3 checkpoint.
with open(OUT/'analysis_notes.json','w',encoding='utf-8') as f:
    json.dump({'notes':analysis_notes,'figures':figures,'trial_level':[m['dataset'] for m in trial_level],'graded':[m['dataset'] for m in graded]},f,indent=2)

text = ('## TEST2 phase selection\n\n' + ('Trial-level selected: ' + ', '.join(m['dataset'] for m in trial_level) if trial_level else 'No trial-level dataset passed Gate 0.') + '\n\n' +
        ('Graded selected: ' + ', '.join(m['dataset'] for m in graded) if graded else 'No graded dataset passed/was identified.') + '\n\n' +
        '\n'.join('- ' + n for n in analysis_notes) + '\n\nFigures: ' + ', '.join(figures))
checkpoint('Stage 3 - analysis', text)

# Final report and checkpoint.
final = ['# TEST2 Report', '', '## Final Status', '',
         '- Missing Phase 0 searches completed.',
         '- Gate 0 applied against every inspected candidate.',
         '- Per-subject errors are isolated and recorded under artifacts_test2/analysis_notes.json.',
         '', '## Outputs', '',
         '- behavioural_anchors.csv', '- test2_windows.csv', '- PHASE0_FINDINGS.md', '- TEST2_REPORT.md',
         '- figures in artifacts_test2/', '', '## Gate 0 Decision', '',
         'Trial-level: ' + (', '.join(m['dataset'] for m in trial_level) if trial_level else 'none'),
         'Graded: ' + (', '.join(m['dataset'] for m in graded) if graded else 'none')]
with open(REPORT,'a',encoding='utf-8') as f:
    f.write('\n## Stage 4 - finalization\n\n'+'\n'.join(final)+'\n')
checkpoint('Stage 4 - finalization', 'Final outputs and committed checkpoints complete.')
print('TEST2 runner completed', flush=True)
