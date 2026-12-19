# TEST2 graded analysis report

## Dataset and verification

DOI: https://doi.org/10.17863/CAM.68959
Subjects found: 20 (expected 20)
EEG channels: 91 (expected 91)
Ordered levels: baseline, mild, moderate, recovery (expected baseline, mild, moderate, recovery)

The HDF5 EEGLAB `.set` files store `EEG/srate`, `EEG/nbchan`, `EEG/pnts`, and `EEG/trials`; `EEG/data` references the companion raw `.fdt` file. In the inspected recording, the raw payload represents 91 channels × 2,500 samples × 39 trials at 250 Hz; the trials are concatenated for windowing. `EEG/spectra` is derived spectral data and was not used as the EEG signal. `datainfo.mat` is an 80 × 5 classic MATLAB cell array: recording name, condition index, an unlabelled field, mean RT, and correct-response count (out of 40). Condition indices 1–4 follow the requested baseline, mild, moderate, recovery ordering.

## Per-level behavioural summary

Accuracy is the mean correct-response count divided by 40; RT is the mean recorded per-condition reaction time (ms).

| Level | Accuracy (%) | Mean RT (ms) |
|---|---:|---:|
| baseline | 94.75 | 1034.05 |
| mild | 85.75 | 951.1 |
| moderate | 67.125 | 1183.5 |
| recovery | 94 | 855.9 |

## Preprocessing and windows

Resampled to 500 Hz, bandpass 0.5–45 Hz, common-average referenced, segmented into non-overlapping 4 s windows. Flat channels (SD ≤ 1e-12) and robust-amplitude outliers (>10× median channel SD) are excluded; their zero-based indices are included per window in graded_windows.csv. Binding proxies are participation ratio, top-5 variance, AR(5) prediction error, and the odd/even partition AR prediction-error difference. Complexity proxies are Lempel–Ziv, permutation entropy (n=5), spectral entropy, and an odd/even covariance log-determinant integrated-information proxy. Delay embedding uses m=10, tau=10 samples.

## Monotone dose-response

The dose response is fitted by choosing the increasing or decreasing isotonic fit with lower squared error; slope is the linear slope of that fit. Half-change is the level nearest half the fitted baseline-to-recovery change. Standardized effect is baseline-to-moderate change divided by pooled subject-level SD.

| Proxy | Direction | Slope | Half-change level | Standardized effect |
|---|---|---:|---:|---:|
| participation_ratio | increasing | 0.0562803 | 1 | 0.1925 |
| top5_variance | decreasing | -0.00271134 | 2 | 0.05393 |
| ar5_prediction_error | increasing | 5.15778e-06 | 2 | -0.1291 |
| binding_score | increasing | 2.7326e-06 | 3 | 0.1378 |
| lempel_ziv | increasing | 0.00501326 | 2 | 0.6226 |
| permutation_entropy | decreasing | -0.00186048 | 1 | 0.4112 |
| spectral_entropy | decreasing | -0.00691891 | 1 | 0.669 |
| integrated_information_proxy | decreasing | -0.694944 | 2 | 0.159 |

Binding vs mean z-scored complexity correlation across subject-level conditions: r=-0.17148.
The prespecified r > 0.8 criterion was not met.

## Dissociation

At mild, behaviour first crosses its impairment threshold while binding_score remains within 20% of its observed span (heuristic preserved-binding dissociation).
Binding-preserved behavioural dissociations: 3 / 18 evaluable subjects. The subject-level screening rule is a first behavioural threshold (accuracy decreases or RT increases vs baseline) with binding within 20% of that subject's full observed binding span; this is a heuristic, not confirmatory inference.

## Excluded channels

Channel indices are zero-based and listed per recording in graded_windows.csv.

## Analysis errors

- None recorded.

## What would have counted against the hypothesis

A behavioural impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.

## Outputs

- graded_subject_level.csv
- graded_windows.csv
- figures/graded_dose_response.svg

## Acquisition attempts

| Attempt | URL | HTTP status | Response / error |
|---|---|---:|---|
| cached archive | file:///home/codespace/.cache/rlzc-consciousness-monitor/cam68959/sedation-restingstate.zip | 200 | verified ZIP already present |
