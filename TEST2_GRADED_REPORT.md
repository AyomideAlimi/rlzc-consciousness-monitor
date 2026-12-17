# TEST2 graded fallback report

## Dataset and verification

DOI: https://doi.org/10.17863/CAM.68959
Subjects found: 20 (expected 20)
EEG channels: not verified (expected 91)
Ordered levels: baseline, mild, moderate, recovery (expected baseline, mild, moderate, recovery)

## Per-level behavioural summary

| Level | Accuracy (%) | Mean RT |
|---|---:|---:|
| baseline | nan | nan |
| mild | nan | nan |
| moderate | nan | nan |
| recovery | nan | nan |

## Preprocessing and windows

Resampled to 500 Hz, bandpass 0.5–45 Hz, common-average referenced, segmented into non-overlapping 4 s windows. Flat channels (SD ≤ 1e-12) and robust-amplitude outliers (>10× median channel SD) are excluded; their zero-based indices are included per window in graded_windows.csv. Metrics use delay embedding m=10, tau=10 samples.

## Monotone dose-response

The dose response is fitted by choosing the increasing or decreasing isotonic fit with lower squared error; slope is the linear slope of that fit. Half-change is the level nearest half the fitted baseline-to-recovery change. Standardized effect is baseline-to-moderate change divided by pooled subject-level SD.

No complete subject-level series available.

## Excluded channels

Channel indices are zero-based and listed per recording in graded_windows.csv.

## Analysis errors

- sub-02: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-02/Sedation-RestingState/02-2010-anest 20100210 135.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-02/Sedation-RestingState/02-2010-anest 20100210 135.006.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-02/Sedation-RestingState/02-2010-anest 20100210 135.014.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-02/Sedation-RestingState/02-2010-anest- 20100210 16.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-03: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-03/Sedation-RestingState/03-2010-anest 20100211 142.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-03/Sedation-RestingState/03-2010-anest 20100211 142.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-03/Sedation-RestingState/03-2010-anest 20100211 142.021.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-03/Sedation-RestingState/03-2010-anest 20100211 142.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-05: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-05/Sedation-RestingState/05-2010-anest 20100223 095.004.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-05/Sedation-RestingState/05-2010-anest 20100223 095.009.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-05/Sedation-RestingState/05-2010-anest 20100223 095.022.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-05/Sedation-RestingState/05-2010-anest 20100223 095.027.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-06: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-06/Sedation-RestingState/06-2010-anest 20100224 093.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-06/Sedation-RestingState/06-2010-anest 20100224 093.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-06/Sedation-RestingState/06-2010-anest 20100224 093.013.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-06/Sedation-RestingState/06-2010-anest 20100224 093.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-07: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-07/Sedation-RestingState/07-2010-anest 20100226 133.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-07/Sedation-RestingState/07-2010-anest 20100226 133.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-07/Sedation-RestingState/07-2010-anest 20100226 133.021.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-07/Sedation-RestingState/07-2010-anest 20100226 133.027.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-08: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-08/Sedation-RestingState/08-2010-anest 20100301 095.004.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-08/Sedation-RestingState/08-2010-anest 20100301 095.010.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-08/Sedation-RestingState/08-2010-anest 20100301 095.015.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-08/Sedation-RestingState/08-2010-anest 20100301 095.028.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-09: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-09/Sedation-RestingState/09-2010-anest 20100301 135.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-09/Sedation-RestingState/09-2010-anest 20100301 135.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-09/Sedation-RestingState/09-2010-anest 20100301 135.021.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-09/Sedation-RestingState/09-2010-anest 20100301 135.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-10: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-10/Sedation-RestingState/10-2010-anest 20100305 130.005.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-10/Sedation-RestingState/10-2010-anest 20100305 130.010.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-10/Sedation-RestingState/10-2010-anest 20100305 130.015.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-10/Sedation-RestingState/10-2010-anest 20100305 130.028.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-13: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-13/Sedation-RestingState/13-2010-anest 20100322 132.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-13/Sedation-RestingState/13-2010-anest 20100322 132.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-13/Sedation-RestingState/13-2010-anest 20100322 132.013.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-13/Sedation-RestingState/13-2010-anest 20100322 132.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-14: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-14/Sedation-RestingState/14-2010-anest 20100324 125.007.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-14/Sedation-RestingState/14-2010-anest 20100324 132.011.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-14/Sedation-RestingState/14-2010-anest 20100324 132.016.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-14/Sedation-RestingState/14-2010-anest 20100324 132.031.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-18: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-18/Sedation-RestingState/18-2010-anest 20100331 140.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-18/Sedation-RestingState/18-2010-anest 20100331 140.009.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-18/Sedation-RestingState/18-2010-anest 20100331 140.014.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-18/Sedation-RestingState/18-2010-anest 20100331 140.027.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-20: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-20/Sedation-RestingState/20-2010-anest 20100414 131.004.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-20/Sedation-RestingState/20-2010-anest 20100414 131.009.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-20/Sedation-RestingState/20-2010-anest 20100414 131.022.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-20/Sedation-RestingState/20-2010-anest 20100414 131.027.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-22: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-22/Sedation-RestingState/22-2010-anest 20100415 132.004.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-22/Sedation-RestingState/22-2010-anest 20100415 132.009.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-22/Sedation-RestingState/22-2010-anest 20100415 132.014.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-22/Sedation-RestingState/22-2010-anest 20100415 154.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-23: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-23/Sedation-RestingState/23-2010-anest 20100420 094.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-23/Sedation-RestingState/23-2010-anest 20100420 094.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-23/Sedation-RestingState/23-2010-anest 20100420 094.022.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-23/Sedation-RestingState/23-2010-anest 20100420 094.027.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-24: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-24/Sedation-RestingState/24-2010-anest 20100420 134.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-24/Sedation-RestingState/24-2010-anest 20100420 134.010.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-24/Sedation-RestingState/24-2010-anest 20100420 134.015.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-24/Sedation-RestingState/24-2010-anest 20100420 134.028.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-25: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-25/Sedation-RestingState/25-2010-anest 20100422 133.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-25/Sedation-RestingState/25-2010-anest 20100422 133.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-25/Sedation-RestingState/25-2010-anest 20100422 133.021.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-25/Sedation-RestingState/25-2010-anest 20100422 133.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-26: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-26/Sedation-RestingState/26-2010-anest 20100507 132.003.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-26/Sedation-RestingState/26-2010-anest 20100507 132.008.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-26/Sedation-RestingState/26-2010-anest 20100507 132.013.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-26/Sedation-RestingState/26-2010-anest 20100507 132.026.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-27: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-27/Sedation-RestingState/27-2010-anest 20100823 104.001.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-27/Sedation-RestingState/27-2010-anest 20100823 104.010.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-27/Sedation-RestingState/27-2010-anest 20100823 104.023.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-27/Sedation-RestingState/27-2010-anest 20100823 104.028.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-28: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-28/Sedation-RestingState/28-2010-anest 20100824 092.004.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-28/Sedation-RestingState/28-2010-anest 20100824 092.011.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-28/Sedation-RestingState/28-2010-anest 20100824 092.016.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-28/Sedation-RestingState/28-2010-anest 20100824 092.029.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-29: condition names absent; sorted filenames assigned to four ordered levels; verify this mapping.
- sub-29/Sedation-RestingState/29-2010-anest 20100921 142.005.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-29/Sedation-RestingState/29-2010-anest 20100921 142.010.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-29/Sedation-RestingState/29-2010-anest 20100921 142.023.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- sub-29/Sedation-RestingState/29-2010-anest 20100921 142.028.set: ValueError: NotImplementedError: Please use HDF reader for matlab v7.3 files, e.g. h5py
- Verification mismatch: 91 EEG channels not confirmed (observed not verified).

## What would have counted against the hypothesis

A behavioural impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.

## Outputs

- graded_subject_level.csv
- graded_windows.csv
- figures/graded_dose_response.svg

## Acquisition attempts

| Attempt | URL | HTTP status | Response / error |
|---|---|---:|---|
| 1 Cambridge Apollo direct file | https://www.repository.cam.ac.uk/bitstreams/e94a6722-da5b-4e53-8673-5e8ec106e0f7/download | 200 | content_length=unknown |
