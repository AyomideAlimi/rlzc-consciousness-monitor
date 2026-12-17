#!/usr/bin/env python3
"""Acquire and analyse the Cambridge Chennu propofol EEG dataset."""
import csv, html, json, math, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path.home() / '.cache/rlzc-consciousness-monitor/cam68959'
ARCHIVE = CACHE / 'sedation-restingstate.zip'
REPORT = ROOT / 'TEST2_GRADED_REPORT.md'
SUBJECTS_CSV = ROOT / 'graded_subject_level.csv'
WINDOWS_CSV = ROOT / 'graded_windows.csv'
FIGURES = ROOT / 'figures'
DIRECT = 'https://www.repository.cam.ac.uk/bitstreams/e94a6722-da5b-4e53-8673-5e8ec106e0f7/download'
ITEM = 'https://www.repository.cam.ac.uk/items/b7817912-50b5-423b-882e-978fb39a49df'
LEVELS = ['baseline', 'mild', 'moderate', 'recovery']
METRICS = ['participation_ratio', 'top5_variance', 'ar5_prediction_error', 'binding_score', 'lempel_ziv', 'permutation_entropy', 'spectral_entropy', 'integrated_information_proxy']
ATTEMPTS = []


def attempt(label, url, status, detail=''):
    rec = dict(attempt=label, url=url, status=str(status), detail=str(detail))
    ATTEMPTS.append(rec)
    print(f'[{label}] URL={url} HTTP_STATUS={status}' + (f' DETAIL={detail}' if detail else ''), flush=True)


def request(url, timeout=60):
    req = urllib.request.Request(url, headers={'User-Agent': 'rlzc-consciousness-monitor/1.0'})
    return urllib.request.urlopen(req, timeout=timeout)


def download(url, label):
    CACHE.mkdir(parents=True, exist_ok=True)
    part = ARCHIVE.with_suffix('.zip.part')
    try:
        with request(url, 90) as r:
            status = getattr(r, 'status', r.getcode())
            size = int(r.headers.get('Content-Length', 0) or 0)
            attempt(label, url, status, f'content_length={size or "unknown"}')
            if not 200 <= status < 300:
                return False
            free = shutil.disk_usage(CACHE).free
            if size and free < size + 256 * 1024**2:
                part.unlink(missing_ok=True)
                attempt(label + ' disk check', url, status, f'insufficient disk space: need {size + 256 * 1024**2} bytes; have {free}')
                return False
            with part.open('wb') as out:
                while True:
                    block = r.read(1024 * 1024)
                    if not block: break
                    out.write(block)
            if size and part.stat().st_size != size:
                raise IOError(f'incomplete download: received {part.stat().st_size} of {size} bytes')
        if not zipfile.is_zipfile(part): raise zipfile.BadZipFile('HTTP response was not a ZIP archive')
        part.replace(ARCHIVE)
        return True
    except urllib.error.HTTPError as e:
        attempt(label, url, e.code, e.reason)
    except Exception as e:
        attempt(label, url, 'ERROR', f'{type(e).__name__}: {e}')
    part.unlink(missing_ok=True)
    return False


def get(url, label):
    try:
        with request(url) as r:
            status = getattr(r, 'status', r.getcode()); body = r.read()
        attempt(label, url, status, f'{len(body)} bytes')
        return body
    except urllib.error.HTTPError as e:
        attempt(label, url, e.code, e.reason)
    except Exception as e:
        attempt(label, url, 'ERROR', f'{type(e).__name__}: {e}')
    return None


def acquire():
    if ARCHIVE.exists() and zipfile.is_zipfile(ARCHIVE):
        attempt('cached archive', ARCHIVE.as_uri(), 200, 'verified ZIP already present'); return True
    if download(DIRECT, '1 Cambridge Apollo direct file'): return True
    page = get(ITEM, '2 Cambridge repository item page')
    if page:
        text = html.unescape(page.decode('utf-8', 'replace')).replace('\\/', '/')
        links = re.findall(r'https?://[^\"\'<>\s\\]+', text)
        links += re.findall(r'(?:contentUrl|downloadUrl)[\"\' ]*:[\"\' ]*([^\"\'<>\s]+)', text, re.I)
        candidates = list(dict.fromkeys(x.rstrip('.,);]') for x in links if 'bitstreams/' in x and '/download' in x))
        if not candidates: attempt('2 item-page link discovery', ITEM, 200, 'no bitstream download URL found')
        for url in candidates:
            if download(url, '2 Cambridge item-page download link'): return True

    gh = 'https://api.github.com/search/repositories?q=' + urllib.parse.quote('"10.17863/CAM.68959" OR Chennu propofol EEG') + '&per_page=10'
    data = get(gh, '3 GitHub mirror search')
    if data:
        try: repos = [x['full_name'] for x in json.loads(data).get('items', []) if x.get('full_name')]
        except Exception as e: repos = []; attempt('3 GitHub results parse', gh, 'PARSE_ERROR', e)
        for repo in repos:
            url = f'https://api.github.com/repos/{repo}/git/trees/HEAD?recursive=1'
            tree = get(url, '3 GitHub repository tree')
            if not tree: continue
            try:
                entries = json.loads(tree).get('tree', [])
                for ent in entries:
                    path = ent.get('path', '')
                    if ent.get('type') == 'blob' and path.lower().endswith('.zip') and any(w in path.lower() for w in ('chennu', 'sedation', '68959', 'cam')):
                        if download(f'https://raw.githubusercontent.com/{repo}/HEAD/{urllib.parse.quote(path)}', '3 GitHub mirror file'): return True
            except Exception as e: attempt('3 GitHub tree parse', url, 'PARSE_ERROR', e)
    osf = 'https://api.osf.io/v2/nodes/?filter%5Btitle%5D=Chennu%20propofol&page%5Bsize%5D=10'
    data = get(osf, '3 OSF copy search')
    if data:
        try: nodes = json.loads(data).get('data', [])
        except Exception as e: nodes = []; attempt('3 OSF results parse', osf, 'PARSE_ERROR', e)
        for node in nodes:
            nid = node.get('id')
            if not nid: continue
            url = f'https://api.osf.io/v2/nodes/{nid}/files/osfstorage/'
            listing = get(url, '3 OSF files listing')
            if not listing: continue
            try:
                for f in json.loads(listing).get('data', []):
                    attrs = f.get('attributes', {}); name = attrs.get('name', '').lower()
                    if name.endswith('.zip') and any(w in name for w in ('chennu', 'sedation', 'cam')):
                        dl = attrs.get('links', {}).get('download') or f.get('links', {}).get('download')
                        if dl and download(dl, '3 OSF mirror file'): return True
            except Exception as e: attempt('3 OSF files parse', url, 'PARSE_ERROR', e)
    return False


def git_checkpoint(paths, message):
    subprocess.run(['git', 'add', '--', *paths], cwd=ROOT, check=False)
    if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode:
        result = subprocess.run(['git', '-c', 'user.name=Copilot CLI', '-c', 'user.email=copilot-cli@example.invalid', 'commit', '-m', message + '\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>'], cwd=ROOT, text=True, capture_output=True)
        print(result.stdout.strip(), flush=True)
        if result.returncode: print('COMMIT_ERROR: ' + result.stderr.strip(), flush=True)


def write_failed():
    rows = ['# TEST2 graded fallback report', '', '## Acquisition failed', '', 'No EEG analysis was run because the dataset could not be acquired.', '', '## Every URL tried and its response', '', '| Attempt | URL | HTTP status | Exact response / error |', '|---|---|---:|---|']
    rows += ['| ' + ' | '.join(str(a[k]).replace('|', '\\|').replace('\n', ' ') for k in ('attempt', 'url', 'status', 'detail')) + ' |' for a in ATTEMPTS]
    rows += ['', '## What would have counted against the hypothesis', '', 'No result can be interpreted because the dataset was not acquired; no evidence for or against the hypothesis is claimed.', '']
    REPORT.write_text('\n'.join(rows), encoding='utf-8')
    git_checkpoint(['scripts/run_graded.py', 'TEST2_GRADED_REPORT.md'], 'TEST2 graded acquisition checkpoint')


def walk(obj, prefix=''):
    import numpy as np
    from scipy.io.matlab import mat_struct
    if isinstance(obj, mat_struct):
        for key in obj._fieldnames or []: yield from walk(getattr(obj, key), f'{prefix}.{key}' if prefix else key)
    elif isinstance(obj, dict):
        for key, val in obj.items():
            if not str(key).startswith('__'): yield from walk(val, f'{prefix}.{key}' if prefix else str(key))
    elif isinstance(obj, np.ndarray) and obj.dtype.names:
        for key in obj.dtype.names: yield from walk(obj[key], f'{prefix}.{key}' if prefix else key)
    elif isinstance(obj, np.ndarray) and obj.dtype == object:
        for i, val in enumerate(obj.flat): yield from walk(val, f'{prefix}[{i}]')
    else: yield prefix, obj


def behavior_summary(vals, np):
    rt, correct = [], []
    for name, val in vals:
        try:
            a = np.asarray(val, dtype=float).squeeze()
            if not a.size or a.ndim > 2: continue
            if re.search(r'rt|reaction.?time|response.?time', name, re.I): rt.append(a)
            if re.search(r'correct|accuracy|num.?correct|ncorrect', name, re.I): correct.append(a)
        except Exception: pass
    def levels(cands):
        if not cands: return None
        a = max(cands, key=lambda x: x.size)
        if a.size == 80: a = a.reshape(20, 4)
        elif a.shape == (4, 20): a = a.T
        elif a.ndim == 1 and a.size == 4: a = np.tile(a, (20, 1))
        elif a.ndim == 2 and a.shape[0] == 4: a = a.T
        elif not (a.ndim == 2 and a.shape[1] == 4): return None
        return a
    r, c = levels(rt), levels(correct); out = []
    for i, level in enumerate(LEVELS):
        rv = float(np.nanmean(r[:, i])) if r is not None else math.nan
        cv = float(np.nanmean(c[:, i])) if c is not None else math.nan
        acc = cv * 100 if math.isfinite(cv) and cv <= 1 else cv / 40 * 100 if math.isfinite(cv) else math.nan
        out.append({'level': level, 'accuracy_percent': acc, 'mean_rt': rv})
    return out


def level_of(path):
    s = path.lower()
    for level, pattern in [('baseline', r'baseline|pre.?sed|awake|rest.?0|condition.?0|cond.?0'), ('mild', r'mild|light|low.?sed|condition.?1|cond.?1'), ('moderate', r'moderate|deep|medium.?sed|condition.?2|cond.?2'), ('recovery', r'recovery|recover|post.?sed|emergence|condition.?3|cond.?3')]:
        if re.search(pattern, s): return level
    return None


def subject_of(path):
    s = Path(path).stem
    m = re.search(r'(?:sub(?:ject)?|participant|s)[-_ ]*0*(\d{1,3})', s, re.I) or re.search(r'(?:^|[_-])0*(\d{1,2})(?:[_-]|$)', s)
    return f'sub-{int(m.group(1)):02d}' if m else None


def eeg_from_entry(path, raw, np, loadmat):
    if Path(path).suffix.lower() == '.mat':
        from io import BytesIO
        vals = list(walk(loadmat(BytesIO(raw), squeeze_me=True, struct_as_record=False)))
        fs = None
        for name, val in vals:
            if re.search(r'(^|[._])(fs|srate|sampling.?rate|sampling.?frequency)([._]|$)', name, re.I):
                try:
                    v = float(np.asarray(val).flat[0]);
                    if 1 <= v <= 10000: fs = v; break
                except Exception: pass
        arrays = []
        for name, val in vals:
            try:
                a = np.asarray(val, dtype=float)
                if a.ndim == 2 and 16 <= min(a.shape) <= 256 and max(a.shape) >= 500:
                    arrays.append((0 if 91 in a.shape else 1, a))
            except Exception: pass
        if not arrays: return None, fs, 'no plausible EEG matrix in MAT file'
        a = min(arrays, key=lambda x: x[0])[1]
        return (a.T if a.shape[0] < a.shape[1] else a), fs, None
    try:
        import mne
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / Path(path).name; f.write_bytes(raw); ext = f.suffix.lower()
            if ext == '.edf': r = mne.io.read_raw_edf(f, preload=True, verbose='ERROR')
            elif ext == '.bdf': r = mne.io.read_raw_bdf(f, preload=True, verbose='ERROR')
            elif ext == '.set': r = mne.io.read_raw_eeglab(f, preload=True, verbose='ERROR')
            else: r = mne.io.read_raw_brainvision(f, preload=True, verbose='ERROR')
            picks = mne.pick_types(r.info, eeg=True, exclude=[])
            return r.get_data(picks=picks).T * 1e6, float(r.info['sfreq']), None
    except Exception as e: return None, None, f'{type(e).__name__}: {e}'


def preprocess(x, fs, np, signal):
    from fractions import Fraction
    x = np.asarray(x, dtype=float)
    if x.ndim != 2: raise ValueError(f'not a 2-D signal: {x.shape}')
    if x.shape[0] < x.shape[1]: x = x.T
    x = np.nan_to_num(x)
    fs = fs or 500.0
    if abs(fs - 500) > 1e-6:
        f = Fraction(500 / fs).limit_denominator(10000); x = signal.resample_poly(x, f.numerator, f.denominator, axis=0)
    sos = signal.butter(4, [0.5, 45], btype='bandpass', fs=500, output='sos')
    x = signal.sosfiltfilt(sos, x, axis=0)
    sd = np.std(x, axis=0); good = sd[sd > 1e-12]; med = float(np.median(good)) if good.size else 0
    bad = [i for i, v in enumerate(sd) if v <= 1e-12 or (med and v > 10 * med)]
    keep = [i for i in range(x.shape[1]) if i not in set(bad)]
    if len(keep) < 2: raise ValueError('fewer than two usable channels')
    x = x[:, keep]; x -= x.mean(axis=1, keepdims=True)
    return x, bad


def ar5(x, np):
    x = np.asarray(x, float); n = len(x)
    if n < 30: return math.nan
    x = x - x.mean(); order = 5; d = np.column_stack([x[order-k-1:n-k-1] for k in range(order)]); y = x[order:]
    cut = max(15, int(.7 * len(y))); coef = np.linalg.lstsq(d[:cut], y[:cut], rcond=None)[0]
    return float(np.sqrt(np.mean((y[cut:] - d[cut:] @ coef) ** 2))) if cut < len(y) else math.nan


def lz(x):
    s = ''.join('1' if v >= 0 else '0' for v in x); n = len(s); i = 0; k = 1; c = 1
    while i + k <= n:
        if s[i:i+k] in s[:i+k-1]: k += 1
        else: c += 1; i += k; k = 1
    return c * math.log2(n) / n if n > 1 else math.nan


def metric_window(x, np, signal):
    # m=10, tau=10 delay embedding; pooled embedded channel covariance feeds PCA proxies.
    n = x.shape[0] - 90
    if n <= 20: raise ValueError('window too short for m=10,tau=10')
    emb = np.stack([x[i*10:i*10+n] for i in range(10)], axis=2).transpose(0, 2, 1).reshape(n*10, x.shape[1])
    eig = np.maximum(np.linalg.eigvalsh(np.cov(emb, rowvar=False)), 0); total = eig.sum()
    pr = total**2 / np.sum(eig**2) if total and np.sum(eig**2) else math.nan
    top5 = np.sort(eig)[-5:].sum()/total if total else math.nan
    mean = x.mean(axis=1); whole = ar5(mean, np)
    halves = [ar5(x[:, ::2].mean(axis=1), np), ar5(x[:, 1::2].mean(axis=1), np)]
    binding = float(np.nanmean(halves) - whole) if math.isfinite(whole) else math.nan
    order = 5; counts = {}
    for i in range(len(mean)-order+1):
        key = tuple(np.argsort(mean[i:i+order], kind='stable')); counts[key] = counts.get(key, 0) + 1
    p = np.array(list(counts.values()), float); p /= p.sum()
    pe = float(-np.sum(p*np.log(p+1e-15))/math.log(math.factorial(order)))
    freq, power = signal.welch(mean, fs=500, nperseg=min(1024, len(mean))); mask = (freq >= .5) & (freq <= 45); power = power[mask]; power = power/power.sum() if power.sum() else power
    se = float(-np.sum(power*np.log(power+1e-15))/math.log(len(power))) if len(power) else math.nan
    odd, even = x[:, ::2], x[:, 1::2]
    def ld(a):
        c = np.atleast_2d(np.cov(a, rowvar=False)); c += np.eye(c.shape[0])*(np.trace(c)/max(1,c.shape[0])*1e-6+1e-12); sign, v=np.linalg.slogdet(c); return v if sign>0 else math.nan
    ii = .5*(ld(odd)+ld(even)-ld(np.column_stack([odd,even])))
    return dict(participation_ratio=float(pr), top5_variance=float(top5), ar5_prediction_error=whole, binding_score=binding,
                lempel_ziv=float(lz(mean)), permutation_entropy=pe, spectral_entropy=se,
                integrated_information_proxy=max(0,float(ii)) if math.isfinite(ii) else math.nan)


def save_csv(path, rows, fields):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def report(verification, behavior, subject_rows, errors, fits=None, final=False):
    lines=['# TEST2 graded fallback report','','## Dataset and verification','',f'DOI: https://doi.org/10.17863/CAM.68959',f"Subjects found: {verification.get('subjects','unknown')} (expected 20)",f"EEG channels: {verification.get('channels','unknown')} (expected 91)",f"Ordered levels: {', '.join(verification.get('levels',[])) or 'not verified'} (expected {', '.join(LEVELS)})",'', '## Per-level behavioural summary','','| Level | Accuracy (%) | Mean RT |','|---|---:|---:|']
    lines += [f"| {r['level']} | {r['accuracy_percent']:.6g} | {r['mean_rt']:.6g} |" for r in behavior] or ['| unavailable | unavailable | unavailable |']
    lines += ['', '## Preprocessing and windows','', 'Resampled to 500 Hz, bandpass 0.5–45 Hz, common-average referenced, segmented into non-overlapping 4 s windows. Flat channels (SD ≤ 1e-12) and robust-amplitude outliers (>10× median channel SD) are excluded; their zero-based indices are included per window in graded_windows.csv. Metrics use delay embedding m=10, tau=10 samples.','','## Monotone dose-response','','The dose response is fitted by choosing the increasing or decreasing isotonic fit with lower squared error; slope is the linear slope of that fit. Half-change is the level nearest half the fitted baseline-to-recovery change. Standardized effect is baseline-to-moderate change divided by pooled subject-level SD.']
    if fits:
        lines += ['', '| Proxy | Direction | Slope | Half-change level | Standardized effect |','|---|---|---:|---:|---:|']
        for k,v in fits.items():
            if k in METRICS: lines.append(f"| {k} | {v['direction']} | {v['slope']:.6g} | {v['half']:.3g} | {v['effect']:.4g} |")
        r=fits.get('correlation', math.nan); lines += ['', f'Binding_score vs mean standardized complexity correlation: r={r:.5g}.', 'This counts against the framework because r > 0.8.' if math.isfinite(r) and r>0.8 else 'The prespecified r > 0.8 criterion was not met.' if math.isfinite(r) else 'Correlation unavailable.','', '## Dissociation','',fits.get('dissociation','Insufficient behavioural data to assess dissociation.')]
    else: lines += ['', 'No complete subject-level series available.']
    lines += ['', '## Excluded channels','','Channel indices are zero-based and listed per recording in graded_windows.csv.','', '## Analysis errors',''] + ['- '+e for e in errors or ['None recorded.']]
    lines += ['', '## What would have counted against the hypothesis','', 'A behavioural impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.','', '## Outputs','', '- graded_subject_level.csv','- graded_windows.csv','- figures/graded_dose_response.svg']
    if final:
        lines += ['', '## Acquisition attempts','','| Attempt | URL | HTTP status | Response / error |','|---|---|---:|---|']
        lines += ['| '+' | '.join(a[k].replace('|','\\|').replace('\n',' ') for k in ('attempt','url','status','detail'))+' |' for a in ATTEMPTS]
    REPORT.write_text('\n'.join(lines)+'\n', encoding='utf-8')


def fits_for(rows, behavior, np):
    if not rows: return {}
    means={}
    for metric in METRICS:
        means[metric]=[]
        for level in LEVELS:
            vals=[float(r[metric]) for r in rows if r['level']==level and math.isfinite(float(r.get(metric,math.nan)))]
            means[metric].append(float(np.mean(vals)) if vals else math.nan)
    fits={}
    for metric,y in means.items():
        valid=np.isfinite(y)
        if valid.sum()<2: continue
        x=np.arange(1,5,dtype=float)[valid]; yy=np.asarray(y)[valid]
        def iso(vals, inc):
            sign=1 if inc else -1; blocks=[]
            for i,v in enumerate(sign*vals):
                blocks.append([i,i,float(v),1])
                while len(blocks)>1 and blocks[-2][2]>blocks[-1][2]:
                    b=blocks.pop(); a=blocks.pop(); n=a[3]+b[3]; blocks.append([a[0],b[1],(a[2]*a[3]+b[2]*b[3])/n,n])
            out=np.empty_like(vals)
            for a,b,v,_ in blocks: out[a:b+1]=sign*v
            return out
        up,down=iso(yy,True),iso(yy,False); yfit=up if np.sum((yy-up)**2)<=np.sum((yy-down)**2) else down
        slope=float(np.polyfit(x,yfit,1)[0]); half=float(x[np.argmin(abs(yfit-(yfit[0]+yfit[-1])/2))]); sd=float(np.std([float(r[metric]) for r in rows if math.isfinite(float(r.get(metric,math.nan)))],ddof=1))
        fits[metric]=dict(slope=slope,half=half,effect=(means[metric][2]-means[metric][0])/sd if sd else math.nan,direction='increasing' if yfit[-1]>=yfit[0] else 'decreasing')
    pairs=[]; bind=[]; comp=[]; complexity=['lempel_ziv','permutation_entropy','spectral_entropy','integrated_information_proxy']
    for r in rows:
        vals=[float(r[m]) for m in complexity if math.isfinite(float(r.get(m,math.nan)))]
        if vals and math.isfinite(float(r.get('binding_score',math.nan))): bind.append(float(r['binding_score'])); comp.append(float(np.mean(vals)))
    corr=float(np.corrcoef(bind,comp)[0,1]) if len(bind)>2 and np.std(bind)>0 and np.std(comp)>0 else math.nan
    fits['correlation']=corr
    if behavior and len(behavior)==4:
        base=behavior[0]; threshold=None
        for i,b in enumerate(behavior[1:],1):
            if (math.isfinite(base['accuracy_percent']) and math.isfinite(b['accuracy_percent']) and b['accuracy_percent']<base['accuracy_percent']) or (math.isfinite(base['mean_rt']) and math.isfinite(b['mean_rt']) and b['mean_rt']>base['mean_rt']): threshold=i; break
        if threshold is None: diss='No behavioural impairment threshold relative to baseline was identified.'
        else:
            y=means.get('binding_score',[math.nan]*4); span=max([v for v in y if math.isfinite(v)],default=0)-min([v for v in y if math.isfinite(v)],default=0)
            if math.isfinite(y[0]) and math.isfinite(y[threshold]) and abs(y[threshold]-y[0])<=.2*span: diss=f"At {LEVELS[threshold]}, behaviour first crosses its impairment threshold while binding_score remains within 20% of its observed span (heuristic preserved-binding dissociation)."
            elif math.isfinite(y[0]) and math.isfinite(y[threshold]) and span: diss=f"At {LEVELS[threshold]}, behaviour is impaired and binding_score changes by {abs(y[threshold]-y[0])/span:.1%} of its span; no preserved-binding dissociation under the 20% heuristic."
            else: diss=f'Behavioural threshold at {LEVELS[threshold]}; binding comparison unavailable.'
    else: diss='Insufficient behavioural summary data to assess dissociation.'
    fits['dissociation']=diss
    return fits


def figure(rows):
    FIGURES.mkdir(parents=True,exist_ok=True); metrics=['binding_score','participation_ratio','lempel_ziv','permutation_entropy','spectral_entropy']; colors=['#2455a4','#e17c05','#3a923a','#aa3377','#36a2ae']; s=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="500"><rect width="100%" height="100%" fill="white"/><text x="450" y="25" text-anchor="middle">Graded dose-response, subject-level means</text>']
    for j,m in enumerate(metrics):
        x0=80+(j%2)*410; y0=65+(j//2)*135; w=320; h=85; vals=[float(r[m]) for r in rows if math.isfinite(float(r.get(m,math.nan)))];
        if not vals: continue
        lo=min(vals); hi=max(vals) or lo+1; hi=hi if hi!=lo else lo+1; means=[]
        for l in LEVELS:
            a=[float(r[m]) for r in rows if r['level']==l and math.isfinite(float(r.get(m,math.nan)))]; means.append(float(np.mean(a)) if a else math.nan)
        s += [f'<text x="{x0+w/2}" y="{y0-8}" text-anchor="middle">{m}</text>',f'<path d="M{x0} {y0} V{y0+h} H{x0+w}" stroke="#444" fill="none"/>']
        pts=[(x0+i*w/3,y0+h-(v-lo)/(hi-lo)*h) for i,v in enumerate(means) if math.isfinite(v)]
        s += [f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}" stroke="{colors[j]}" stroke-width="2" fill="none"/>' for a,b in zip(pts,pts[1:])]
        s += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{colors[j]}"/>' for x,y in pts]
        s += [f'<text x="{x0+i*w/3}" y="{y0+h+15}" text-anchor="middle" font-size="10">{l}</text>' for i,l in enumerate(LEVELS)]
    s.append('</svg>'); (FIGURES/'graded_dose_response.svg').write_text('\n'.join(s),encoding='utf-8')


def analyse(np, signal, loadmat):
    errors=[]; behavior=[]; subject_rows=[]; window_rows=[]; named=set(); channels=[]
    with zipfile.ZipFile(ARCHIVE) as z:
        files=[f for f in z.infolist() if not f.is_dir()]
        for f in files:
            if Path(f.filename).name.lower()=='datainfo.mat':
                try:
                    from io import BytesIO
                    behavior=behavior_summary(list(walk(loadmat(BytesIO(z.read(f)),squeeze_me=True,struct_as_record=False))),np)
                    if any(math.isfinite(b['mean_rt']) or math.isfinite(b['accuracy_percent']) for b in behavior): break
                except Exception as e: errors.append(f'{f.filename}: {type(e).__name__}: {e}')
        recs=[f for f in files if Path(f.filename).suffix.lower() in ('.mat','.edf','.bdf','.set','.vhdr') and Path(f.filename).name.lower()!='datainfo.mat']
        grouped={}
        for f in recs:
            sid=subject_of(f.filename)
            if sid: grouped.setdefault(sid,[]).append(f)
        if len(grouped)!=20:
            parents={}
            for f in recs:
                p=str(Path(f.filename).parent)
                if p not in ('','.'): parents.setdefault(p,[]).append(f)
            if len(parents)==20: grouped={f'sub-{i:02d}':v for i,(_,v) in enumerate(sorted(parents.items()),1)}
        for sid, entries in sorted(grouped.items()):
            entries.sort(key=lambda f:f.filename.lower()); mapped=[(f,level_of(f.filename)) for f in entries]
            if len(entries)==4 and all(l is None for _,l in mapped):
                mapped=list(zip(entries,LEVELS)); errors.append(f'{sid}: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.')
            for f,level in mapped:
                if not level: errors.append(f'{f.filename}: cannot map filename to condition; skipped.'); continue
                named.add(level)
                try:
                    x,fs,err=eeg_from_entry(f.filename,z.read(f),np,loadmat)
                    if err or x is None: raise ValueError(err or 'no signal')
                    if 91 in x.shape: channels.append(91)
                    x,bad=preprocess(x,fs,np,signal)
                    if x.shape[1]<32: raise ValueError(f'only {x.shape[1]} retained channels')
                    per=[]; wi=0
                    for start in range(0,len(x)-1999,2000):
                        met=metric_window(x[start:start+2000],np,signal); per.append(met)
                        window_rows.append(dict(subject=sid,level=level,level_order=LEVELS.index(level)+1,window_index=wi,start_s=start/500,end_s=(start+2000)/500,sampling_rate_hz=500,input_channels=int(np.asarray(x).shape[1]+len(bad)),retained_channels=x.shape[1],excluded_channel_indices=';'.join(map(str,bad)),**met)); wi+=1
                    if not per: raise ValueError('recording shorter than one 4-second window')
                    row=dict(subject=sid,level=level,level_order=LEVELS.index(level)+1,windows=len(per),retained_channels=x.shape[1],excluded_channel_indices=';'.join(map(str,bad)))
                    for m in METRICS:
                        a=[p[m] for p in per if math.isfinite(p[m])]; row[m]=float(np.mean(a)) if a else math.nan
                    subject_rows.append(row)
                except Exception as e: errors.append(f'{sid}/{f.filename}: {type(e).__name__}: {e}')
            if any(r['subject']==sid for r in subject_rows):
                sf=['subject','level','level_order','windows','retained_channels','excluded_channel_indices']+METRICS
                wf=['subject','level','level_order','window_index','start_s','end_s','sampling_rate_hz','input_channels','retained_channels','excluded_channel_indices']+METRICS
                save_csv(SUBJECTS_CSV,subject_rows,sf); save_csv(WINDOWS_CSV,window_rows,wf)
                ver={'subjects':len(grouped),'channels':91 if channels else 'not verified','levels':[x for x in LEVELS if x in named]}
                report(ver,behavior,subject_rows,errors,fits_for(subject_rows,behavior,np))
                git_checkpoint(['scripts/run_graded.py','TEST2_GRADED_REPORT.md','graded_subject_level.csv','graded_windows.csv','figures/graded_dose_response.svg'],f'TEST2 graded checkpoint: {sid}')
                print(f'CHECKPOINT subject={sid}',flush=True)
    ver={'subjects':len(grouped),'channels':91 if channels and len(channels)==len(subject_rows) else (max([r.get('retained_channels',0) for r in subject_rows],default='not verified')),'levels':[x for x in LEVELS if x in named]}
    if len(grouped)!=20: errors.append(f'Verification mismatch: {len(grouped)} subjects found; expected 20.')
    if ver['channels']!=91: errors.append(f"Verification mismatch: 91 EEG channels not confirmed (observed {ver['channels']}).")
    if ver['levels']!=LEVELS: errors.append(f'Verification mismatch: levels found {ver["levels"]}; expected {LEVELS}.')
    fits=fits_for(subject_rows,behavior,np)
    sf=['subject','level','level_order','windows','retained_channels','excluded_channel_indices']+METRICS
    wf=['subject','level','level_order','window_index','start_s','end_s','sampling_rate_hz','input_channels','retained_channels','excluded_channel_indices']+METRICS
    save_csv(SUBJECTS_CSV,subject_rows,sf); save_csv(WINDOWS_CSV,window_rows,wf); figure(subject_rows); report(ver,behavior,subject_rows,errors,fits,True)
    git_checkpoint(['scripts/run_graded.py','TEST2_GRADED_REPORT.md','graded_subject_level.csv','graded_windows.csv','figures/graded_dose_response.svg'],'TEST2 graded final analysis')
    print('BEHAVIOUR LEVEL TABLE',flush=True); print('level,accuracy_percent,mean_rt',flush=True)
    for b in behavior: print(f"{b['level']},{b['accuracy_percent']},{b['mean_rt']}",flush=True)
    print(f'Verification: {ver}',flush=True)


def main():
    if not acquire(): write_failed(); print('ACQUISITION_FAILED; report written; stopping.',flush=True); return 2
    try:
        import numpy as np
        from scipy import signal
        from scipy.io import loadmat
    except Exception as e:
        ATTEMPTS.append(dict(attempt='local dependencies',url='Python environment',status='ERROR',detail=f'{type(e).__name__}: {e}')); write_failed(); return 2
    try: analyse(np,signal,loadmat)
    except Exception as e:
        ATTEMPTS.append(dict(attempt='analysis',url=ARCHIVE.as_uri(),status='ERROR',detail=f'{type(e).__name__}: {e}')); print(f'ANALYSIS_ERROR: {type(e).__name__}: {e}',flush=True); write_failed(); return 1
    return 0

if __name__=='__main__': sys.exit(main())
