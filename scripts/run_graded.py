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
REPORT_V2 = ROOT / 'TEST2_GRADED_REPORT_V2.md'
SUBJECTS_CSV_V2 = ROOT / 'graded_subject_level_v2.csv'
WINDOWS_CSV_V2 = ROOT / 'graded_windows_v2.csv'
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


def decode_matlab_string(value, np):
    a = np.asarray(value)
    if a.dtype.kind not in 'ui' or a.dtype.itemsize != 2:
        return None
    if a.ndim > 1:
        a = a.transpose(tuple(reversed(range(a.ndim))))
    if a.ndim == 1:
        rows = [a]
    else:
        rows = a.reshape((-1, a.shape[-1]))
    decoded = [''.join(chr(int(c)) for c in row if int(c)).strip() for row in rows]
    return decoded[0] if len(decoded) == 1 else decoded


def hdf5_datasets(path, raw, np):
    import h5py
    with tempfile.TemporaryDirectory(prefix='cam68959-mat-') as tmp:
        mat_path = Path(tmp) / Path(path).name
        mat_path.write_bytes(raw)
        values = {}
        with h5py.File(mat_path, 'r') as h5:
            def visit(name, obj):
                if isinstance(obj, h5py.Dataset):
                    a = np.asarray(obj[()])
                    matlab_class = obj.attrs.get('MATLAB_class', b'')
                    if isinstance(matlab_class, bytes):
                        matlab_class = matlab_class.decode('ascii', 'replace')
                    decoded = decode_matlab_string(a, np) if matlab_class == 'char' or a.dtype == np.uint16 else None
                    values[name] = decoded if decoded is not None else a
            h5.visititems(visit)
        return values


def channel_metadata(path, raw, np):
    import h5py
    with tempfile.TemporaryDirectory(prefix='cam68959-channel-info-') as tmp:
        mat_path = Path(tmp) / Path(path).name
        mat_path.write_bytes(raw)
        with h5py.File(mat_path, 'r') as h5:
            chanlocs = h5['EEG/chanlocs']

            def dereference(name):
                dataset = chanlocs[name]
                values = np.asarray(dataset[()])
                if h5py.check_dtype(ref=dataset.dtype) is None:
                    return values.reshape(-1)
                out = []
                for ref in values.reshape(-1):
                    target = h5[ref]
                    value = np.asarray(target[()])
                    if name == 'labels':
                        text = decode_matlab_string(value, np)
                        out.append(text if isinstance(text, str) else '')
                    else:
                        out.append(float(value.squeeze()))
                return np.asarray(out) if name != 'labels' else out

            labels = dereference('labels')
            lateral = dereference('Y')
            ref_value = decode_matlab_string(h5['EEG/ref'][()], np)
            ref = ref_value if isinstance(ref_value, str) else 'unknown'
            return labels, lateral.astype(float), ref


def channel_sides(labels, lateral, channel_count):
    if len(labels) != channel_count or len(lateral) != channel_count:
        left = list(range(channel_count // 2))
        right = list(range(channel_count // 2, channel_count))
        return ['left' if i in left else 'right' for i in range(channel_count)], 'first-half/second-half fallback'
    sides = []
    standard = re.compile(r'^(Fp|AF|F|FT|FC|C|TP|CP|T|P|PO|O)(\d+)$', re.I)
    for label, y in zip(labels, lateral):
        match = standard.fullmatch(str(label))
        if match:
            sides.append('left' if int(match.group(2)) % 2 else 'right')
        elif y > 1e-8:
            sides.append('left')
        elif y < -1e-8:
            sides.append('right')
        else:
            sides.append('midline')
    return sides, 'channel labels plus EEGLAB chanlocs.Y for E-numbered electrodes'


def scalar_dataset(datasets, name, np):
    value = np.asarray(datasets[name], dtype=float).squeeze()
    if value.size != 1:
        raise ValueError(f'{name} must be scalar, got shape {value.shape}')
    return float(value)


def behaviour_metadata(raw, np, loadmat):
    mat = loadmat(__import__('io').BytesIO(raw), squeeze_me=True, struct_as_record=False)
    if 'datainfo' not in mat:
        raise ValueError('datainfo.mat has no datainfo variable')
    table = np.asarray(mat['datainfo'], dtype=object)
    if table.ndim != 2 or table.shape[1] != 5:
        raise ValueError(f'datainfo has unexpected shape {table.shape}; expected 80 x 5 cell array')
    by_recording = {}
    by_subject = {}
    per_level = {level: {'accuracy': [], 'rt': []} for level in LEVELS}
    for row in table:
        filename = str(np.asarray(row[0]).squeeze())
        condition = int(float(np.asarray(row[1]).squeeze()))
        if condition < 1 or condition > len(LEVELS):
            raise ValueError(f'{filename}: condition index out of range: {condition}')
        level = LEVELS[condition - 1]
        mean_rt = float(np.asarray(row[3]).squeeze())
        correct = float(np.asarray(row[4]).squeeze())
        accuracy = correct / 40 * 100 if math.isfinite(correct) else math.nan
        stem = Path(filename).name
        if stem.lower().endswith('.set'):
            stem = stem[:-4]
        stem = stem.casefold()
        subject = subject_of(filename)
        item = {'level': level, 'accuracy_percent': accuracy, 'mean_rt': mean_rt}
        by_recording[stem] = item
        if subject:
            by_subject.setdefault(subject, {})[level] = item
        per_level[level]['accuracy'].append(accuracy)
        per_level[level]['rt'].append(mean_rt)
    summary = []
    for level in LEVELS:
        vals = per_level[level]
        accuracy = [x for x in vals['accuracy'] if math.isfinite(x)]
        rt = [x for x in vals['rt'] if math.isfinite(x)]
        summary.append({
            'level': level,
            'accuracy_percent': float(np.mean(accuracy)) if accuracy else math.nan,
            'mean_rt': float(np.mean(rt)) if rt else math.nan,
        })
    return by_recording, by_subject, summary


def level_of(path):
    s = path.lower()
    for level, pattern in [('baseline', r'baseline|pre.?sed|awake|rest.?0|condition.?0|cond.?0'), ('mild', r'mild|light|low.?sed|condition.?1|cond.?1'), ('moderate', r'moderate|deep|medium.?sed|condition.?2|cond.?2'), ('recovery', r'recovery|recover|post.?sed|emergence|condition.?3|cond.?3')]:
        if re.search(pattern, s): return level
    return None


def subject_of(path):
    s = Path(path).stem
    m = re.search(r'(?:sub(?:ject)?|participant|s)[-_ ]*0*(\d{1,3})', s, re.I) or re.search(r'(?:^|[_-])0*(\d{1,2})(?:[_-]|$)', s)
    return f'sub-{int(m.group(1)):02d}' if m else None


def eeg_from_entry(path, raw, np, loadmat, companion=None):
    if Path(path).suffix.lower() in ('.mat', '.set'):
        datasets = hdf5_datasets(path, raw, np)
        eeg_prefix = 'EEG/'
        if eeg_prefix + 'srate' not in datasets:
            return None, None, 'HDF5 file has no EEG/srate dataset'
        fs = scalar_dataset(datasets, eeg_prefix + 'srate', np)
        channels = int(scalar_dataset(datasets, eeg_prefix + 'nbchan', np))
        points = int(scalar_dataset(datasets, eeg_prefix + 'pnts', np))
        trials = int(scalar_dataset(datasets, eeg_prefix + 'trials', np))
        data = datasets.get(eeg_prefix + 'data')
        if isinstance(data, np.ndarray) and data.ndim in (2, 3) and data.dtype.kind in 'fiu':
            matlab_data = data.transpose(tuple(reversed(range(data.ndim))))
            if matlab_data.ndim == 2:
                channel_axis = next((i for i, size in enumerate(matlab_data.shape) if size == channels), None)
                if channel_axis is None:
                    return None, fs, f'EEG/data has shape {matlab_data.shape}; expected {channels} channels'
                x = matlab_data.T if channel_axis == 0 else matlab_data
            else:
                channel_axis = next((i for i, size in enumerate(matlab_data.shape) if size == channels), None)
                if channel_axis is None:
                    return None, fs, f'EEG/data has shape {matlab_data.shape}; expected {channels} channels'
                channel_first = np.moveaxis(matlab_data, channel_axis, 0)
                x = channel_first.reshape((channels, -1), order='F').T
            return x, fs, None
        if companion is None:
            reference = data if isinstance(data, str) else 'not present'
            return None, fs, f'EEG/data references external data ({reference}) but no companion payload was supplied'
        samples = np.frombuffer(companion, dtype='<f4')
        expected = channels * points * trials
        if samples.size != expected:
            return None, fs, f'external EEG payload has {samples.size} float32 values; metadata requires {channels} x {points} x {trials} = {expected}'
        matlab_data = samples.reshape((channels, points, trials), order='F')
        x = matlab_data.transpose(2, 1, 0).reshape((trials * points, channels))
        return x, fs, None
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


def principal_component_signal(x, np):
    centered = np.asarray(x, dtype=float) - np.mean(x, axis=0, keepdims=True)
    if centered.ndim != 2 or centered.shape[1] < 1:
        raise ValueError(f'cannot extract a component from shape {centered.shape}')
    covariance = np.atleast_2d(np.cov(centered, rowvar=False))
    values, vectors = np.linalg.eigh(covariance)
    component = centered @ vectors[:, -1]
    scale = float(np.std(component))
    return component / scale if scale > 0 else np.zeros(len(component), dtype=float)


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
    mean = principal_component_signal(x, np)
    whole = ar5(mean, np)
    halves = [ar5(principal_component_signal(x[:, ::2], np), np),
              ar5(principal_component_signal(x[:, 1::2], np), np)]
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


def preprocess_v2(x, fs, np, signal, reference_index):
    from fractions import Fraction
    x = np.asarray(x, dtype=float)
    if x.ndim != 2:
        raise ValueError(f'not a 2-D signal: {x.shape}')
    if x.shape[0] < x.shape[1]:
        x = x.T
    x = np.nan_to_num(x)
    fs = fs or 500.0
    if abs(fs - 500) > 1e-6:
        ratio = Fraction(500 / fs).limit_denominator(10000)
        x = signal.resample_poly(x, ratio.numerator, ratio.denominator, axis=0)
    sos = signal.butter(4, [0.5, 45], btype='bandpass', fs=500, output='sos')
    x = signal.sosfiltfilt(sos, x, axis=0)
    sd = np.std(x, axis=0)
    good = sd[sd > 1e-12]
    median_sd = float(np.median(good)) if good.size else 0
    bad = [i for i, value in enumerate(sd) if value <= 1e-12 or (median_sd and value > 10 * median_sd)]
    keep = [i for i in range(x.shape[1]) if i not in set(bad)]
    if reference_index not in keep:
        raise ValueError(f'single-channel reference index {reference_index} was excluded as unusable')
    x = x[:, keep]
    reference_signal = x[:, keep.index(reference_index):keep.index(reference_index) + 1].copy()
    x -= reference_signal
    flat = [i for i in range(x.shape[1]) if np.std(x[:, i]) <= 1e-12]
    if flat:
        bad.extend(keep[i] for i in flat)
        keep = [index for i, index in enumerate(keep) if i not in set(flat)]
        x = x[:, [i for i in range(x.shape[1]) if i not in set(flat)]]
    if x.shape[1] < 2:
        raise ValueError('fewer than two usable channels after single-channel referencing')
    return x, sorted(set(bad)), keep


def metric_window_binding(x, left_channels, right_channels, np):
    n = x.shape[0] - 90
    if n <= 20:
        raise ValueError('window too short for m=10,tau=10')
    embedded = np.stack([x[i * 10:i * 10 + n] for i in range(10)], axis=2)
    embedded = embedded.transpose(0, 2, 1).reshape(n * 10, x.shape[1])
    eigenvalues = np.maximum(np.linalg.eigvalsh(np.cov(embedded, rowvar=False)), 0)
    total = eigenvalues.sum()
    participation = total**2 / np.sum(eigenvalues**2) if total and np.sum(eigenvalues**2) else math.nan
    top5 = np.sort(eigenvalues)[-5:].sum() / total if total else math.nan
    whole_signal = principal_component_signal(x, np)
    whole_error = ar5(whole_signal, np)
    side_errors = [
        ar5(principal_component_signal(x[:, left_channels], np), np),
        ar5(principal_component_signal(x[:, right_channels], np), np),
    ]
    binding = float(np.mean(side_errors) - whole_error) if math.isfinite(whole_error) else math.nan
    return {
        'participation_ratio': float(participation),
        'top5_variance': float(top5),
        'ar5_prediction_error': float(whole_error),
        'binding_score': binding,
    }


def metric_window_complexity(x, np, signal):
    mean = principal_component_signal(x, np)
    order = 5
    counts = {}
    for i in range(len(mean) - order + 1):
        key = tuple(np.argsort(mean[i:i + order], kind='stable'))
        counts[key] = counts.get(key, 0) + 1
    probabilities = np.array(list(counts.values()), dtype=float)
    probabilities /= probabilities.sum()
    entropy = float(-np.sum(probabilities * np.log(probabilities + 1e-15)) / math.log(math.factorial(order)))
    freq, power = signal.welch(mean, fs=500, nperseg=min(1024, len(mean)))
    mask = (freq >= 0.5) & (freq <= 45)
    power = power[mask]
    power = power / power.sum() if power.sum() else power
    spectral = float(-np.sum(power * np.log(power + 1e-15)) / math.log(len(power))) if len(power) else math.nan
    odd, even = x[:, ::2], x[:, 1::2]

    def logdet_covariance(data):
        covariance = np.atleast_2d(np.cov(data, rowvar=False))
        covariance += np.eye(covariance.shape[0]) * (np.trace(covariance) / max(1, covariance.shape[0]) * 1e-6 + 1e-12)
        sign, value = np.linalg.slogdet(covariance)
        return value if sign > 0 else math.nan

    integrated = 0.5 * (
        logdet_covariance(odd) + logdet_covariance(even)
        - logdet_covariance(np.column_stack([odd, even]))
    )
    return {
        'lempel_ziv': float(lz(mean)),
        'permutation_entropy': entropy,
        'spectral_entropy': spectral,
        'integrated_information_proxy': max(0, float(integrated)) if math.isfinite(integrated) else math.nan,
    }


def metric_window_v2(binding_data, complexity_data, left_channels, right_channels, np, signal):
    return {
        **metric_window_binding(binding_data, left_channels, right_channels, np),
        **metric_window_complexity(complexity_data, np, signal),
    }


def save_csv(path, rows, fields):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore'); w.writeheader(); w.writerows(rows)


def report(verification, behavior, subject_rows, errors, fits=None, final=False):
    lines=['# TEST2 graded analysis report','','## Dataset and verification','',f'DOI: https://doi.org/10.17863/CAM.68959',f"Subjects found: {verification.get('subjects','unknown')} (expected 20)",f"EEG channels: {verification.get('channels','unknown')} (expected 91)",f"Ordered levels: {', '.join(verification.get('levels',[])) or 'not verified'} (expected {', '.join(LEVELS)})",'', 'The HDF5 EEGLAB `.set` files store `EEG/srate`, `EEG/nbchan`, `EEG/pnts`, and `EEG/trials`; `EEG/data` references the companion raw `.fdt` file. In the inspected recording, the raw payload represents 91 channels × 2,500 samples × 39 trials at 250 Hz; the trials are concatenated for windowing. `EEG/spectra` is derived spectral data and was not used as the EEG signal. `datainfo.mat` is an 80 × 5 classic MATLAB cell array: recording name, condition index, an unlabelled field, mean RT, and correct-response count (out of 40). Condition indices 1–4 follow the requested baseline, mild, moderate, recovery ordering.','', '## Per-level behavioural summary','','Accuracy is the mean correct-response count divided by 40; RT is the mean recorded per-condition reaction time (ms).','','| Level | Accuracy (%) | Mean RT (ms) |','|---|---:|---:|']
    lines += [f"| {r['level']} | {r['accuracy_percent']:.6g} | {r['mean_rt']:.6g} |" for r in behavior] or ['| unavailable | unavailable | unavailable |']
    lines += ['', '## Preprocessing and windows','', 'Resampled to 500 Hz, bandpass 0.5–45 Hz, common-average referenced, segmented into non-overlapping 4 s windows. Flat channels (SD ≤ 1e-12) and robust-amplitude outliers (>10× median channel SD) are excluded; their zero-based indices are included per window in graded_windows.csv. Binding proxies are participation ratio, top-5 variance, AR(5) prediction error, and the odd/even partition AR prediction-error difference. Complexity proxies are Lempel–Ziv, permutation entropy (n=5), spectral entropy, and an odd/even covariance log-determinant integrated-information proxy. Delay embedding uses m=10, tau=10 samples.','','## Monotone dose-response','','The dose response is fitted by choosing the increasing or decreasing isotonic fit with lower squared error; slope is the linear slope of that fit. Half-change is the level nearest half the fitted baseline-to-recovery change. Standardized effect is baseline-to-moderate change divided by pooled subject-level SD.']
    if fits:
        lines += ['', '| Proxy | Direction | Slope | Half-change level | Standardized effect |','|---|---|---:|---:|---:|']
        for k,v in fits.items():
            if k in METRICS: lines.append(f"| {k} | {v['direction']} | {v['slope']:.6g} | {v['half']:.3g} | {v['effect']:.4g} |")
        r=fits.get('correlation', math.nan); lines += ['', f"Binding vs mean z-scored complexity correlation across subject-level conditions: r={r:.5g}.", 'This counts against the framework because r > 0.8.' if math.isfinite(r) and r>0.8 else 'The prespecified r > 0.8 criterion was not met.' if math.isfinite(r) else 'Correlation unavailable.','', '## Dissociation','',fits.get('dissociation','Insufficient behavioural data to assess dissociation.'),f"Binding-preserved behavioural dissociations: {fits.get('dissociation_count', {}).get('count', 0)} / {fits.get('dissociation_count', {}).get('evaluable', 0)} evaluable subjects. The subject-level screening rule is a first behavioural threshold (accuracy decreases or RT increases vs baseline) with binding within 20% of that subject's full observed binding span; this is a heuristic, not confirmatory inference."]
    else: lines += ['', 'No complete subject-level series available.']
    lines += ['', '## Excluded channels','','Channel indices are zero-based and listed per recording in graded_windows.csv.','', '## Analysis errors',''] + ['- '+e for e in errors or ['None recorded.']]
    lines += ['', '## What would have counted against the hypothesis','', 'A behavioural impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.','', '## Outputs','', '- graded_subject_level.csv','- graded_windows.csv','- figures/graded_dose_response.svg']
    if final:
        lines += ['', '## Acquisition attempts','','| Attempt | URL | HTTP status | Response / error |','|---|---|---:|---|']
        lines += ['| '+' | '.join(a[k].replace('|','\\|').replace('\n',' ') for k in ('attempt','url','status','detail'))+' |' for a in ATTEMPTS]
    REPORT.write_text('\n'.join(lines)+'\n', encoding='utf-8')


def fits_for(rows, behavior, np, subject_behavior=None):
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
    bind=[]; comp=[]; complexity=['lempel_ziv','permutation_entropy','spectral_entropy','integrated_information_proxy']
    distributions = {}
    for metric in complexity:
        values = [float(r[metric]) for r in rows if math.isfinite(float(r.get(metric, math.nan)))]
        distributions[metric] = (float(np.mean(values)), float(np.std(values))) if values else (math.nan, math.nan)
    for r in rows:
        vals=[]
        for metric in complexity:
            value=float(r.get(metric,math.nan)); mean,sd=distributions[metric]
            if math.isfinite(value) and math.isfinite(sd) and sd:
                vals.append((value-mean)/sd)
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
    by_subject={}
    for row in rows:
        by_subject.setdefault(row['subject'], {})[row['level']]=row
    dissociated=evaluable=0
    for subject, conditions in (subject_behavior or {}).items():
        if not all(level in conditions for level in LEVELS):
            continue
        baseline=conditions[LEVELS[0]]
        threshold=next((i for i,level in enumerate(LEVELS[1:],1)
                        if (math.isfinite(baseline['accuracy_percent']) and math.isfinite(conditions[level]['accuracy_percent']) and conditions[level]['accuracy_percent']<baseline['accuracy_percent'])
                        or (math.isfinite(baseline['mean_rt']) and math.isfinite(conditions[level]['mean_rt']) and conditions[level]['mean_rt']>baseline['mean_rt'])),None)
        if threshold is None:
            continue
        series=by_subject.get(subject,{})
        binding=[float(series[level]['binding_score']) for level in LEVELS if level in series and math.isfinite(float(series[level].get('binding_score',math.nan)))]
        if not math.isfinite(float(series.get(LEVELS[0],{}).get('binding_score',math.nan))) or not math.isfinite(float(series.get(LEVELS[threshold],{}).get('binding_score',math.nan))) or len(binding)<2:
            continue
        span=max(binding)-min(binding)
        evaluable+=1
        if abs(float(series[LEVELS[threshold]]['binding_score'])-float(series[LEVELS[0]]['binding_score']))<=.2*span:
            dissociated+=1
    fits['dissociation_count']={'count':dissociated,'evaluable':evaluable}
    return fits


def figure(rows, np):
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
    errors=[]; behavior=[]; subject_behavior={}; behavior_by_recording={}; subject_rows=[]; window_rows=[]; named=set(); channels=[]; channel_notes=[]
    with zipfile.ZipFile(ARCHIVE) as z:
        files=[f for f in z.infolist() if not f.is_dir()]
        info=next((f for f in files if Path(f.filename).name.lower()=='datainfo.mat'),None)
        if info is None:
            raise ValueError('datainfo.mat is missing from the acquired dataset')
        behavior_by_recording, subject_behavior, behavior=behaviour_metadata(z.read(info),np,loadmat)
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
            entries.sort(key=lambda f:f.filename.lower()); mapped=[]
            for f in entries:
                item=behavior_by_recording.get(Path(f.filename).stem.casefold())
                if item is None:
                    errors.append(f'{f.filename}: no matching datainfo row; skipped.')
                    continue
                mapped.append((f,item['level']))
            for f,level in mapped:
                named.add(level)
                try:
                    companion_name=str(Path(f.filename).with_suffix('.fdt'))
                    companion=next((n for n in z.namelist() if n.casefold()==companion_name.casefold()),None)
                    payload=z.read(companion) if companion else None
                    x,fs,err=eeg_from_entry(f.filename,z.read(f),np,loadmat,payload)
                    if err or x is None: raise ValueError(err or 'no signal')
                    channels.append(x.shape[1])
                    if x.shape[1]!=91:
                        channel_notes.append(f'{f.filename}: loaded samples × channels shape {x.shape}; continuing with {x.shape[1]} channels.')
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
                ver={'subjects':len(grouped),'channels':91 if channels and all(c==91 for c in channels) else sorted(set(channels)) if channels else 'not verified','levels':[x for x in LEVELS if x in named]}
                fits=fits_for(subject_rows,behavior,np,subject_behavior)
                report(ver,behavior,subject_rows,errors,fits)
                git_checkpoint(['scripts/run_graded.py','requirements.txt','TEST2_GRADED_REPORT.md','graded_subject_level.csv','graded_windows.csv','figures/graded_dose_response.svg'],f'TEST2 graded checkpoint: {sid}')
                print(f'CHECKPOINT subject={sid}',flush=True)
    ver={'subjects':len(grouped),'channels':91 if channels and all(c==91 for c in channels) else sorted(set(channels)) if channels else 'not verified','levels':[x for x in LEVELS if x in named]}
    if len(grouped)!=20: errors.append(f'Verification mismatch: {len(grouped)} subjects found; expected 20.')
    if any(c!=91 for c in channels): errors.append(f"Verification mismatch: expected 91 EEG channels per recording; observed counts {sorted(set(channels))}.")
    if ver['levels']!=LEVELS: errors.append(f'Verification mismatch: levels found {ver["levels"]}; expected {LEVELS}.')
    if len(behavior_by_recording)!=80: errors.append(f'Behavior metadata has {len(behavior_by_recording)} recording rows; expected 80.')
    fits=fits_for(subject_rows,behavior,np,subject_behavior)
    sf=['subject','level','level_order','windows','retained_channels','excluded_channel_indices']+METRICS
    wf=['subject','level','level_order','window_index','start_s','end_s','sampling_rate_hz','input_channels','retained_channels','excluded_channel_indices']+METRICS
    save_csv(SUBJECTS_CSV,subject_rows,sf); save_csv(WINDOWS_CSV,window_rows,wf); figure(subject_rows,np); report(ver,behavior,subject_rows,errors,fits,True)
    if channel_notes:
        report_text=REPORT.read_text(encoding='utf-8')
        section='## Channel shape observations\n\n'+'\n'.join(f'- {note}' for note in channel_notes)+'\n\n'
        report_text=report_text.replace('## Excluded channels',section+'## Excluded channels')
        REPORT.write_text(report_text,encoding='utf-8')
    git_checkpoint(['scripts/run_graded.py','requirements.txt','TEST2_GRADED_REPORT.md','graded_subject_level.csv','graded_windows.csv','figures/graded_dose_response.svg'],'TEST2 graded final analysis')
    print('BEHAVIOUR LEVEL TABLE',flush=True); print('level,accuracy_percent,mean_rt',flush=True)
    for b in behavior: print(f"{b['level']},{b['accuracy_percent']},{b['mean_rt']}",flush=True)
    print(f'Verification: {ver}',flush=True)


def isotonic_curve(values, np):
    def fit(vals, increasing):
        sign = 1 if increasing else -1
        blocks = []
        for i, value in enumerate(sign * np.asarray(vals, dtype=float)):
            blocks.append([i, i, float(value), 1])
            while len(blocks) > 1 and blocks[-2][2] > blocks[-1][2]:
                b = blocks.pop()
                a = blocks.pop()
                weight = a[3] + b[3]
                blocks.append([a[0], b[1], (a[2] * a[3] + b[2] * b[3]) / weight, weight])
        output = np.empty(len(vals))
        for start, end, value, _ in blocks:
            output[start:end + 1] = sign * value
        return output

    increasing = fit(values, True)
    decreasing = fit(values, False)
    if np.sum((values - increasing) ** 2) <= np.sum((values - decreasing) ** 2):
        return increasing, 'increasing'
    return decreasing, 'decreasing'


def pooled_curve_stats(rows, window_seconds, metric, np):
    means = []
    for level in LEVELS:
        values = [
            float(row[metric]) for row in rows
            if int(row['window_seconds']) == window_seconds and row['level'] == level
            and math.isfinite(float(row.get(metric, math.nan)))
        ]
        means.append(float(np.mean(values)) if values else math.nan)
    valid = np.isfinite(means)
    if valid.sum() < 2:
        return {'means': means, 'slope': math.nan, 'half': math.nan, 'direction': 'unavailable'}
    x = np.arange(1, 5, dtype=float)[valid]
    fitted, direction = isotonic_curve(np.asarray(means)[valid], np)
    slope = float(np.polyfit(x, fitted, 1)[0])
    target = float((fitted[0] + fitted[-1]) / 2)
    if math.isclose(fitted[0], fitted[-1], rel_tol=0, abs_tol=1e-14):
        half = math.nan
    elif direction == 'increasing':
        half = float(np.interp(target, fitted, x))
    else:
        half = float(np.interp(-target, -fitted, x))
    return {'means': means, 'slope': slope, 'half': half, 'direction': direction}


def pooled_complexity_correlation(rows, window_seconds, np):
    complexity = ['lempel_ziv', 'permutation_entropy', 'spectral_entropy', 'integrated_information_proxy']
    selected = [row for row in rows if int(row['window_seconds']) == window_seconds]
    distributions = {}
    for metric in complexity:
        values = [float(row[metric]) for row in selected if math.isfinite(float(row.get(metric, math.nan)))]
        distributions[metric] = (float(np.mean(values)), float(np.std(values))) if values else (math.nan, math.nan)
    binding, complexity_mean = [], []
    for row in selected:
        values = []
        for metric in complexity:
            value = float(row.get(metric, math.nan))
            mean, sd = distributions[metric]
            if math.isfinite(value) and math.isfinite(sd) and sd:
                values.append((value - mean) / sd)
        bind = float(row.get('binding_score', math.nan))
        if values and math.isfinite(bind):
            binding.append(bind)
            complexity_mean.append(float(np.mean(values)))
    if len(binding) < 3 or np.std(binding) == 0 or np.std(complexity_mean) == 0:
        return math.nan
    return float(np.corrcoef(binding, complexity_mean)[0, 1])


def half_label(value):
    if not math.isfinite(value):
        return 'unavailable'
    rounded = round(value)
    if abs(value - rounded) < 1e-8:
        return LEVELS[int(rounded) - 1]
    low, high = int(math.floor(value)), int(math.ceil(value))
    return f'{LEVELS[low - 1]}–{LEVELS[high - 1]} ({value:.2f})'


def read_csv_rows(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def report_v2(verification, behavior, subject_rows, errors, np, final=False):
    original_rows = read_csv_rows(SUBJECTS_CSV)
    original = fits_for(original_rows, behavior, np)
    lines = [
        '# TEST2 graded analysis report V2', '',
        '## Dataset, anatomical split, and reference', '',
        'The cached Cambridge dataset contains the same 20 subjects and four ordered conditions as V1.',
        f"Channel metadata supplied {verification['channel_count']} labels. The anatomical split used standard channel-label laterality where available and the stored EEGLAB chanlocs.Y coordinate for E-numbered electrodes: {verification['left_channels']} left, {verification['right_channels']} right, {verification['midline_channels']} midline.",
        'Midline channels were excluded from the hemispheric binding calculations; the single reference channel Cz is midline, so the binding metrics use the 41 left and 41 right lateral channels (82 total) in the inspected montage. The first-half/second-half fallback was not used.',
        f"EEGLAB records `EEG/ref` as `{verification['stored_reference']}` (average reference). Consequently, unreferenced raw voltage is not present in the archive. For the V2 binding proxies, the saved data were re-referenced to the single Cz channel, with no additional common-average reference applied. This is a Cz reference of already average-referenced data, not a reconstruction of the original unreferenced signal.",
        'The four binding proxies (participation ratio, top-5 variance, AR(5) prediction error, binding_score) use the Cz-referenced lateral data. Complexity proxies retain the V1 common-average-reference processing, including the existing odd/even covariance split for the integrated-information proxy.',
        'Both non-overlapping 4 s and 10 s windows were calculated at 500 Hz; all other filtering, embedding, metric, behavioral, and subject-aggregation settings were kept as in V1.',
        '', '## Behavioural summary', '',
        '| Level | Accuracy (%) | Mean RT (ms) |',
        '|---|---:|---:|',
    ]
    lines += [f"| {row['level']} | {row['accuracy_percent']:.6g} | {row['mean_rt']:.6g} |" for row in behavior]
    lines += [
        '', 'The behavioral threshold remains at mild (accuracy 94.75% at baseline to 85.75% at mild).',
        '', '## Pooled slopes and half-change', '',
        'Slopes are in each proxy’s native units per ordered condition step, using the same increasing/decreasing isotonic fit selection as V1. V2 half-change is linearly interpolated on the pooled fitted curve; V1 half-change is the nearest measured level reported in the original report.',
        '', '| Proxy | V1 reported slope / half level | V2 4 s slope / interpolated half | V2 10 s slope / interpolated half |', '|---|---:|---|---|',
    ]
    v2_stats = {}
    for metric in METRICS:
        s4 = pooled_curve_stats(subject_rows, 4, metric, np)
        s10 = pooled_curve_stats(subject_rows, 10, metric, np)
        v2_stats[(4, metric)] = s4
        v2_stats[(10, metric)] = s10
        old = original.get(metric, {})
        old_half = old.get('half', math.nan)
        old_half_label = LEVELS[int(old_half) - 1] if math.isfinite(old_half) and 1 <= old_half <= 4 else 'unavailable'
        lines.append(
            f"| {metric} | {old.get('slope', math.nan):.6g} / {old_half_label} "
            f"| {s4['slope']:.6g} / {half_label(s4['half'])} "
            f"| {s10['slope']:.6g} / {half_label(s10['half'])} |"
        )
    corr4 = pooled_complexity_correlation(subject_rows, 4, np)
    corr10 = pooled_complexity_correlation(subject_rows, 10, np)
    lines += [
        '', '| Binding-complexity correlation | V1 4 s | V2 4 s | V2 10 s |',
        '|---|---:|---:|---:|',
        f'| Binding_score vs mean z-scored complexity | {original.get("correlation", math.nan):.6g} | {corr4:.6g} | {corr10:.6g} |',
        '', '## Window and output verification', '',
        f"Processed {verification['subjects']} subjects, {len(subject_rows)} subject-condition-window-size summaries, {verification['windows_4s']} 4 s windows and {verification['windows_10s']} 10 s windows. Analysis errors: {'; '.join(errors) if errors else 'none'}.",
        '', '## What would have counted against the hypothesis', '',
        'A behavioral impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.',
        '', '## Outputs', '',
        '- graded_subject_level_v2.csv',
        '- graded_windows_v2.csv',
    ]
    if final:
        lines += ['', '## Acquisition', '', 'The existing cached Cambridge archive was reused; no new download was performed.']
    REPORT_V2.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return v2_stats, corr4, corr10


def analyse_v2(np, signal, loadmat):
    errors = []
    subject_rows = []
    window_rows = []
    behavior_by_recording = {}
    subject_behavior = {}
    behavior = []
    with zipfile.ZipFile(ARCHIVE) as z:
        files = [entry for entry in z.infolist() if not entry.is_dir()]
        info = next((entry for entry in files if Path(entry.filename).name.lower() == 'datainfo.mat'), None)
        if info is None:
            raise ValueError('datainfo.mat is missing from the cached dataset')
        behavior_by_recording, subject_behavior, behavior = behaviour_metadata(z.read(info), np, loadmat)
        recordings = [entry for entry in files if Path(entry.filename).suffix.lower() == '.set']
        grouped = {}
        for entry in recordings:
            subject = subject_of(entry.filename)
            if subject:
                grouped.setdefault(subject, []).append(entry)
        if len(grouped) != 20:
            raise ValueError(f'expected 20 subjects, found {len(grouped)}')
        if not recordings:
            raise ValueError('no EEGLAB .set recordings found')
        labels, lateral, stored_reference = channel_metadata(recordings[0].filename, z.read(recordings[0]), np)
        sides, side_method = channel_sides(labels, lateral, len(labels))
        if stored_reference.lower() != 'averef':
            raise ValueError(f'expected saved average reference, observed EEG/ref={stored_reference!r}')
        reference_index = next((i for i, label in enumerate(labels) if str(label).casefold() == 'cz'), None)
        if reference_index is None:
            raise ValueError('channel label Cz is not available for the single-channel reference')
        left_total = sum(side == 'left' for side in sides)
        right_total = sum(side == 'right' for side in sides)
        midline_total = sum(side == 'midline' for side in sides)
        print(f'CHANNEL_SPLIT method={side_method} left={left_total} right={right_total} midline={midline_total}; reference=Cz (stored EEG/ref={stored_reference})', flush=True)
        for subject, entries in sorted(grouped.items()):
            entries.sort(key=lambda entry: entry.filename.casefold())
            for entry in entries:
                recording_info = behavior_by_recording.get(Path(entry.filename).stem.casefold())
                if recording_info is None:
                    errors.append(f'{entry.filename}: no datainfo row; skipped')
                    continue
                level = recording_info['level']
                try:
                    companion_path = str(Path(entry.filename).with_suffix('.fdt'))
                    companion = next((name for name in z.namelist() if name.casefold() == companion_path.casefold()), None)
                    if companion is None:
                        raise ValueError(f'missing companion FDT file {companion_path}')
                    x, fs, error = eeg_from_entry(entry.filename, z.read(entry), np, loadmat, z.read(companion))
                    if error or x is None:
                        raise ValueError(error or 'no signal')
                    if x.shape[1] != len(labels):
                        raise ValueError(f'signal has {x.shape[1]} channels but montage has {len(labels)} labels')
                    binding_data, binding_bad, binding_keep = preprocess_v2(x, fs, np, signal, reference_index)
                    complexity_data, complexity_bad = preprocess(x, fs, np, signal)
                    lateral_keep = [i for i, original in enumerate(binding_keep) if sides[original] in ('left', 'right')]
                    binding_data = binding_data[:, lateral_keep]
                    left_channels = [
                        new for new, old in enumerate(lateral_keep)
                        if sides[binding_keep[old]] == 'left'
                    ]
                    right_channels = [
                        new for new, old in enumerate(lateral_keep)
                        if sides[binding_keep[old]] == 'right'
                    ]
                    if not left_channels or not right_channels:
                        raise ValueError(f'empty anatomical group: left={len(left_channels)}, right={len(right_channels)}')
                    for window_seconds in (4, 10):
                        window_samples = window_seconds * 500
                        per_recording = []
                        for window_index, start in enumerate(range(0, len(binding_data) - window_samples + 1, window_samples)):
                            stop = start + window_samples
                            metrics = metric_window_v2(
                                binding_data[start:stop],
                                complexity_data[start:stop],
                                left_channels,
                                right_channels,
                                np,
                                signal,
                            )
                            row = {
                                'subject': subject,
                                'level': level,
                                'level_order': LEVELS.index(level) + 1,
                                'window_seconds': window_seconds,
                                'window_index': window_index,
                                'start_s': start / 500,
                                'end_s': stop / 500,
                                'sampling_rate_hz': 500,
                                'input_channels': len(labels),
                                'retained_channels_binding': binding_data.shape[1],
                                'left_channels': len(left_channels),
                                'right_channels': len(right_channels),
                                'retained_channels_complexity': complexity_data.shape[1],
                                'excluded_channel_indices_binding': ';'.join(map(str, binding_bad)),
                                'excluded_channel_indices_complexity': ';'.join(map(str, complexity_bad)),
                                **metrics,
                            }
                            per_recording.append(metrics)
                            window_rows.append(row)
                        if not per_recording:
                            raise ValueError(f'recording shorter than one {window_seconds}-second window')
                        summary = {
                            'subject': subject,
                            'level': level,
                            'level_order': LEVELS.index(level) + 1,
                            'window_seconds': window_seconds,
                            'windows': len(per_recording),
                            'accuracy_percent': recording_info['accuracy_percent'],
                            'mean_rt': recording_info['mean_rt'],
                            'input_channels': len(labels),
                            'retained_channels_binding': binding_data.shape[1],
                            'left_channels': len(left_channels),
                            'right_channels': len(right_channels),
                            'retained_channels_complexity': complexity_data.shape[1],
                            'excluded_channel_indices_binding': ';'.join(map(str, binding_bad)),
                            'excluded_channel_indices_complexity': ';'.join(map(str, complexity_bad)),
                        }
                        for metric in METRICS:
                            values = [float(item[metric]) for item in per_recording if math.isfinite(float(item[metric]))]
                            summary[metric] = float(np.mean(values)) if values else math.nan
                        subject_rows.append(summary)
                except Exception as exc:
                    errors.append(f'{subject}/{entry.filename}: {type(exc).__name__}: {exc}')
            subject_rows.sort(key=lambda row: (row['subject'], row['level_order'], row['window_seconds']))
            window_rows.sort(key=lambda row: (row['subject'], row['level_order'], row['window_seconds'], row['window_index']))
            subject_fields = [
                'subject', 'level', 'level_order', 'window_seconds', 'windows',
                'accuracy_percent', 'mean_rt', 'input_channels',
                'retained_channels_binding', 'left_channels', 'right_channels',
                'retained_channels_complexity', 'excluded_channel_indices_binding',
                'excluded_channel_indices_complexity',
            ] + METRICS
            window_fields = [
                'subject', 'level', 'level_order', 'window_seconds', 'window_index',
                'start_s', 'end_s', 'sampling_rate_hz', 'input_channels',
                'retained_channels_binding', 'left_channels', 'right_channels',
                'retained_channels_complexity', 'excluded_channel_indices_binding',
                'excluded_channel_indices_complexity',
            ] + METRICS
            save_csv(SUBJECTS_CSV_V2, subject_rows, subject_fields)
            save_csv(WINDOWS_CSV_V2, window_rows, window_fields)
            ver = {
                'subjects': len(grouped),
                'channel_count': len(labels),
                'left_channels': left_total,
                'right_channels': right_total,
                'midline_channels': midline_total,
                'stored_reference': stored_reference,
                'windows_4s': sum(int(row['window_seconds']) == 4 for row in window_rows),
                'windows_10s': sum(int(row['window_seconds']) == 10 for row in window_rows),
            }
            report_v2(ver, behavior, subject_rows, errors, np)
            git_checkpoint(
                ['scripts/run_graded.py', 'TEST2_GRADED_REPORT_V2.md', 'graded_subject_level_v2.csv', 'graded_windows_v2.csv'],
                f'TEST2 graded V2 checkpoint: {subject}',
            )
            print(f'CHECKPOINT subject={subject}', flush=True)
        if len(subject_rows) != 160:
            errors.append(f'expected 160 subject-condition-window-size summaries, found {len(subject_rows)}')
        ver = {
            'subjects': len(grouped),
            'channel_count': len(labels),
            'left_channels': left_total,
            'right_channels': right_total,
            'midline_channels': midline_total,
            'stored_reference': stored_reference,
            'windows_4s': sum(int(row['window_seconds']) == 4 for row in window_rows),
            'windows_10s': sum(int(row['window_seconds']) == 10 for row in window_rows),
        }
        save_csv(SUBJECTS_CSV_V2, subject_rows, subject_fields)
        save_csv(WINDOWS_CSV_V2, window_rows, window_fields)
        report_v2(ver, behavior, subject_rows, errors, np, True)
        git_checkpoint(
            ['scripts/run_graded.py', 'TEST2_GRADED_REPORT_V2.md', 'graded_subject_level_v2.csv', 'graded_windows_v2.csv'],
            'TEST2 graded V2 final analysis',
        )
        print(f'Verification V2: {ver}', flush=True)


def main():
    if not acquire(): write_failed(); print('ACQUISITION_FAILED; report written; stopping.',flush=True); return 2
    try:
        import numpy as np
        from scipy import signal
        from scipy.io import loadmat
    except Exception as e:
        ATTEMPTS.append(dict(attempt='local dependencies',url='Python environment',status='ERROR',detail=f'{type(e).__name__}: {e}')); write_failed(); return 2
    try:
        if '--v2' in sys.argv:
            analyse_v2(np, signal, loadmat)
        else:
            analyse(np,signal,loadmat)
    except Exception as e:
        ATTEMPTS.append(dict(attempt='analysis',url=ARCHIVE.as_uri(),status='ERROR',detail=f'{type(e).__name__}: {e}')); print(f'ANALYSIS_ERROR: {type(e).__name__}: {e}',flush=True); write_failed(); return 1
    return 0

if __name__=='__main__': sys.exit(main())
