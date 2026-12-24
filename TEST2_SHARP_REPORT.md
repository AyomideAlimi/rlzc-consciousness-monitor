# TEST2 sharp-transition test — ds004541

## Acquisition and coverage

- Dataset: OpenNeuro ds004541, snapshot 1.0.0, dataset DOI `10.18112/openneuro.ds004541.v1.0.0`, CC0.
- Metadata was cloned from `https://github.com/OpenNeuroDatasets/ds004541.git`; EDF data are stored locally under `data/ds004541/` (ignored by Git).
- Intended participant IDs: sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, sub-10, sub-11.
- Snapshot coverage is **not** two sessions for every participant: ses-01 exists for all eight, and ses-02 exists only for sub-11. The sub-11 events contain no loc or roc.
- Completed recordings: sub-02/ses-01, sub-03/ses-01, sub-04/ses-01, sub-07/ses-01, sub-08/ses-01, sub-09/ses-01, sub-10/ses-01, sub-11/ses-01, sub-11/ses-02.
- Sub-02 session-01 EDF path: `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-02/ses-01/eeg/sub-02_ses-01_task-anesthesia_eeg.edf` (HTTP 200; 295,411,352 bytes).
- Local EDF paths:
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-02/ses-01/eeg/sub-02_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-03/ses-01/eeg/sub-03_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-04/ses-01/eeg/sub-04_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-07/ses-01/eeg/sub-07_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-08/ses-01/eeg/sub-08_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-09/ses-01/eeg/sub-09_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-10/ses-01/eeg/sub-10_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-11/ses-01/eeg/sub-11_ses-01_task-anesthesia_eeg.edf`
- `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-11/ses-02/eeg/sub-11_ses-02_task-anesthesia_eeg.edf`
- The sub-02 EDF contains 69 channels including one stim channel; channels.tsv identifies the 58 EEG channels and distinguishes ten auxiliary channels that MNE otherwise labels EEG.

## Events

Unique trial_type values across all available EEG event files: `baseline`, `end`, `loc`, `motor`, `other`, `roc`, `start`, `tetanic/1`, `tetanic/2`, `verbal/soft`, `verbal/strong`.

Onsets are seconds from recording start; samples are the literal event-table values. `loc` and `roc` matching is case-insensitive.

| Subject | Session | loc onset / sample | roc onset / sample | roc - loc (s) | Both? |
|---|---|---:|---:|---:|:---:|
| sub-02 | ses-01 | 895.848000 / 895848 | 1970.693000 / 1970693 | 1074.845 | yes |
| sub-03 | ses-01 | 897.309000 / 897309 | 1456.794000 / 1456794 | 559.485 | yes |
| sub-04 | ses-01 | 1026.446000 / 1026446 | 4773.877000 / 4773877 | 3747.431 | yes |
| sub-07 | ses-01 | 981.542000 / 981542 | 2594.025000 / 2594025 | 1612.483 | yes |
| sub-08 | ses-01 | 785.033000 / 785033 | 2085.152000 / 2085152 | 1300.119 | yes |
| sub-09 | ses-01 | 993.448000 / 993448 | 1366.690000 / 1366690 | 373.242 | yes |
| sub-10 | ses-01 | 761.013000 / 761013 | 3103.811000 / 3103811 | 2342.798 | yes |
| sub-11 | ses-01 | — | — | — | no |
| sub-11 | ses-02 | — | — | — | no |

### All event rows

| Subject | Session | trial_type | onset (s) | sample | duration (s) | value |
|---|---|---|---:|---:|---:|---:|
| sub-02 | ses-01 | baseline | 82.188000 | 82188 | 0.0 | 1 |
| sub-02 | ses-01 | start | 385.205000 | 385205 | 0.0 | 6 |
| sub-02 | ses-01 | verbal/soft | 496.477000 | 496477 | 0.0 | 9 |
| sub-02 | ses-01 | verbal/strong | 625.635000 | 625635 | 0.0 | 10 |
| sub-02 | ses-01 | motor | 745.356000 | 745356 | 0.0 | 4 |
| sub-02 | ses-01 | tetanic/1 | 885.848000 | 885848 | 0.0 | 7 |
| sub-02 | ses-01 | loc | 895.848000 | 895848 | 0.0 | 3 |
| sub-02 | ses-01 | end | 948.420000 | 948420 | 0.0 | 2 |
| sub-02 | ses-01 | tetanic/2 | 1068.999000 | 1068999 | 0.0 | 8 |
| sub-02 | ses-01 | roc | 1970.693000 | 1970693 | 0.0 | 5 |
| sub-03 | ses-01 | baseline | 54.862000 | 54862 | 0.0 | 1 |
| sub-03 | ses-01 | start | 764.146000 | 764146 | 0.0 | 5 |
| sub-03 | ses-01 | verbal/soft | 887.309000 | 887309 | 0.0 | 7 |
| sub-03 | ses-01 | loc | 897.309000 | 897309 | 0.0 | 3 |
| sub-03 | ses-01 | tetanic/1 | 1024.709000 | 1024709 | 0.0 | 6 |
| sub-03 | ses-01 | end | 1072.701000 | 1072701 | 0.0 | 2 |
| sub-03 | ses-01 | roc | 1456.794000 | 1456794 | 0.0 | 4 |
| sub-04 | ses-01 | start | 611.308000 | 611308 | 0.0 | 6 |
| sub-04 | ses-01 | verbal/soft | 770.155000 | 770155 | 0.0 | 9 |
| sub-04 | ses-01 | verbal/strong | 894.737000 | 894737 | 0.0 | 10 |
| sub-04 | ses-01 | motor | 1015.098000 | 1015098 | 0.0 | 3 |
| sub-04 | ses-01 | loc | 1026.446000 | 1026446 | 0.0 | 2 |
| sub-04 | ses-01 | tetanic/1 | 1140.460000 | 1140460 | 0.0 | 7 |
| sub-04 | ses-01 | tetanic/2 | 1295.617000 | 1295617 | 0.0 | 8 |
| sub-04 | ses-01 | other | 1302.471000 | 1302471 | 0.0 | 4 |
| sub-04 | ses-01 | end | 2293.889000 | 2293889 | 0.0 | 1 |
| sub-04 | ses-01 | roc | 4773.877000 | 4773877 | 0.0 | 5 |
| sub-07 | ses-01 | start | 603.355000 | 603355 | 0.0 | 5 |
| sub-07 | ses-01 | verbal/soft | 739.999000 | 739999 | 0.0 | 8 |
| sub-07 | ses-01 | verbal/strong | 856.926000 | 856926 | 0.0 | 9 |
| sub-07 | ses-01 | motor | 977.534000 | 977534 | 0.0 | 3 |
| sub-07 | ses-01 | loc | 981.542000 | 981542 | 0.0 | 2 |
| sub-07 | ses-01 | tetanic/1 | 1097.582000 | 1097582 | 0.0 | 6 |
| sub-07 | ses-01 | tetanic/2 | 1213.394000 | 1213394 | 0.0 | 7 |
| sub-07 | ses-01 | end | 1260.245000 | 1260245 | 0.0 | 1 |
| sub-07 | ses-01 | roc | 2594.025000 | 2594025 | 0.0 | 4 |
| sub-08 | ses-01 | start | 526.022000 | 526022 | 0.0 | 5 |
| sub-08 | ses-01 | verbal/soft | 655.269000 | 655269 | 0.0 | 7 |
| sub-08 | ses-01 | verbal/strong | 768.957000 | 768957 | 0.0 | 8 |
| sub-08 | ses-01 | loc | 785.033000 | 785033 | 0.0 | 2 |
| sub-08 | ses-01 | end | 824.233000 | 824233 | 0.0 | 1 |
| sub-08 | ses-01 | motor | 901.033000 | 901033 | 0.0 | 3 |
| sub-08 | ses-01 | tetanic/1 | 1070.128000 | 1070128 | 0.0 | 6 |
| sub-08 | ses-01 | roc | 2085.152000 | 2085152 | 0.0 | 4 |
| sub-09 | ses-01 | verbal/soft | 498.302000 | 498302 | 0.0 | 7 |
| sub-09 | ses-01 | start | 502.297000 | 502297 | 0.0 | 5 |
| sub-09 | ses-01 | verbal/soft | 624.633000 | 624633 | 0.0 | 7 |
| sub-09 | ses-01 | verbal/strong | 744.072000 | 744072 | 0.0 | 8 |
| sub-09 | ses-01 | motor | 862.780000 | 862780 | 0.0 | 3 |
| sub-09 | ses-01 | tetanic/1 | 985.179000 | 985179 | 0.0 | 6 |
| sub-09 | ses-01 | loc | 993.448000 | 993448 | 0.0 | 2 |
| sub-09 | ses-01 | end | 1031.148000 | 1031148 | 0.0 | 1 |
| sub-09 | ses-01 | roc | 1366.690000 | 1366690 | 0.0 | 4 |
| sub-10 | ses-01 | baseline | 10.815000 | 10815 | 0.0 | 1 |
| sub-10 | ses-01 | start | 509.992000 | 509992 | 0.0 | 6 |
| sub-10 | ses-01 | verbal/soft | 630.067000 | 630067 | 0.0 | 8 |
| sub-10 | ses-01 | verbal/strong | 753.706000 | 753706 | 0.0 | 9 |
| sub-10 | ses-01 | loc | 761.013000 | 761013 | 0.0 | 3 |
| sub-10 | ses-01 | motor | 872.821000 | 872821 | 0.0 | 4 |
| sub-10 | ses-01 | tetanic/1 | 996.707000 | 996707 | 0.0 | 7 |
| sub-10 | ses-01 | end | 1169.916000 | 1169916 | 0.0 | 2 |
| sub-10 | ses-01 | roc | 3103.811000 | 3103811 | 0.0 | 5 |
| sub-11 | ses-01 | other | 237.682000 | 237682 | 0.0 | 2 |
| sub-11 | ses-01 | start | 436.309000 | 436309 | 0.0 | 3 |
| sub-11 | ses-01 | verbal/soft | 528.575000 | 528575 | 0.0 | 5 |
| sub-11 | ses-01 | verbal/strong | 653.370000 | 653370 | 0.0 | 6 |
| sub-11 | ses-01 | verbal/strong | 778.432000 | 778432 | 0.0 | 6 |
| sub-11 | ses-01 | motor | 780.705000 | 780705 | 0.0 | 1 |
| sub-11 | ses-01 | tetanic/1 | 942.288000 | 942288 | 0.0 | 4 |
| sub-11 | ses-01 | tetanic/1 | 949.956000 | 949956 | 0.0 | 4 |
| sub-11 | ses-02 | baseline | 52.531000 | 52531 | 0.0 | 1 |
| sub-11 | ses-02 | other | 237.682000 | 237682 | 0.0 | 3 |
| sub-11 | ses-02 | start | 436.309000 | 436309 | 0.0 | 4 |
| sub-11 | ses-02 | verbal/soft | 528.575000 | 528575 | 0.0 | 6 |
| sub-11 | ses-02 | verbal/strong | 653.370000 | 653370 | 0.0 | 7 |
| sub-11 | ses-02 | verbal/strong | 778.432000 | 778432 | 0.0 | 7 |
| sub-11 | ses-02 | motor | 780.705000 | 780705 | 0.0 | 2 |
| sub-11 | ses-02 | tetanic/1 | 942.288000 | 942288 | 0.0 | 5 |
| sub-11 | ses-02 | tetanic/1 | 949.956000 | 949956 | 0.0 | 5 |

Participants with both loc and roc: sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, and sub-10 (7/8 participants).
The complete event-table extraction is also in `test2_sharp_events.csv`.

## Channel-quality gate

MNE EDF load: 1000 Hz, 2,139,600 samples (2,139.600 s). The channels.tsv EEG list (58 channels) was used; auxiliary channels were excluded.
PowerLineFrequency is `n/a` in the sidecar. Welch power in the first 60 s showed a 50 Hz peak-to-local-background ratio of 43.3513 versus 1.26449 at 60 Hz; the 50 Hz notch was selected.
Conditioning order: notch at 50 Hz, high-pass 0.5 Hz, then per-channel demean. Unusable rule: flat if variance <= max(1e-24 V², 1e-12 × median variance), or variance > 10 × the median.
For sub-02 ses-01: conditioned median variance 3.63932211141e-06 V²; 0 flat and 16 above 10× median; **42/58 usable (gate PASS)**.
channels.tsv marks 9 EEG channels good and 49 bad; the statistical gate is independent of those labels. The complete raw offset/variance and conditioned variance for each channel are in `test2_sharp_channel_quality_sub02.csv`.
Under the variance rule, all 9 channels.tsv-good channels pass, 33 of the 49 channels.tsv-bad channels pass, and the other 16 flagged-bad channels are excluded.

## Preprocessing and proxy parameters

- Resample to 500 Hz; notch at the stronger of the 50/60 Hz lines (estimated from the first 60 s); high-pass 0.5 Hz; then analysis band-pass 0.5–45 Hz.
- Common-average reference across channels passing the variance gate. EDF trigger and non-EEG auxiliary channels excluded.
- Non-overlapping 4 s windows; incomplete trailing samples omitted. Baseline is first 120 s. Transition is within ±30 s of loc or roc; pre is before loc; post is after roc; windows between those transition bands are `between`; recordings without loc are `unanchored`.
- Delay embedding: m=10, tau=10 samples at 500 Hz; participation ratio and top-five variance fraction from the pooled 10-lag covariance spectrum.
- AR(5): one-step prediction error with pooled channel-wise 5-lag least-squares coefficients, reported in V².
- Partition irreducibility: Gaussian log-determinant total correlation across odd-numbered left and even-numbered right electrodes; midline `z` channels excluded from the split.
- Binding composite: within-recording z-scores averaged across participation ratio, top-five variance fraction, negative AR(5) error, and partition irreducibility; higher values are defined as stronger binding.
- Complexity: Lempel–Ziv 78 phrase count normalized by log2(window samples)/window samples on median-binarized ensemble activity; permutation entropy m=5/tau=1 averaged across channels and normalized by log2(5!); Welch spectral entropy on 0.5–45 Hz.
- Integrated-information proxy: coarse two-signal Gaussian Φ approximation from mean standardized left/right hemisphere signals, with nonnegative clipping.
- Change points: PELT with L2 cost, minimum segment length 5 windows, jump 1, penalty 3 ln(number of windows). The reported point is the PELT boundary with the largest adjacent-segment standardized mean shift. Shift is post minus pre in within-recording SD units; slopes are standardized units/second.

## Per-recording sharp-change results

Full records, including signed/absolute shift, offset from loc, and pre/post slopes: `test2_sharp_change_points.csv`.

| Subject | Session | Proxy | CP time (s) | Offset from loc (s) | Post − pre (z) | Pre slope (z/s) | Post slope (z/s) |
|---|---|---|---:|---:|---:|---:|---:|
| sub-02 | ses-01 | ar5_prediction_error_v2 | 54 | -841.848000 | -5.2980006 | 0.71203581 | 3.1391838e-05 |
| sub-02 | ses-01 | binding_composite | 22 | -873.848000 | -4.2572123 | -0.070592413 | -0.22398635 |
| sub-02 | ses-01 | integrated_information_proxy | 738 | -157.848000 | 2.9055618 | 0.00074365391 | 0.017556487 |
| sub-02 | ses-01 | lempel_ziv | 1798 | 902.152000 | -1.68449 | 0.00087871317 | -0.0031058952 |
| sub-02 | ses-01 | participation_ratio | 1798 | 902.152000 | -1.773757 | -0.0006655903 | -0.00028406939 |
| sub-02 | ses-01 | partition_irreducibility | 90 | -805.848000 | -1.8809319 | -0.010935622 | 0.0012164504 |
| sub-02 | ses-01 | permutation_entropy_n5 | 2094 | 1198.152000 | -2.7900182 | -0.00062473364 | -0.030004195 |
| sub-02 | ses-01 | spectral_entropy_0_5_45 | 1798 | 902.152000 | -1.6980864 | -0.00027251555 | 0.00084712237 |
| sub-02 | ses-01 | top5_variance_fraction | 1798 | 902.152000 | 1.8404663 | 0.00014084558 | 0.0013552596 |
| sub-03 | ses-01 | ar5_prediction_error_v2 | 1114 | 216.691000 | 3.9088812 | -0.0044964471 | -0.24503917 |
| sub-03 | ses-01 | binding_composite | 1130 | 232.691000 | 2.9822488 | -0.21298116 | -0.0034193609 |
| sub-03 | ses-01 | integrated_information_proxy | 902 | 4.691000 | 1.8124382 | -0.00027337781 | -0.0011355632 |
| sub-03 | ses-01 | lempel_ziv | 1430 | 532.691000 | 1.3528633 | 0.0024887339 | 0.00015072719 |
| sub-03 | ses-01 | participation_ratio | 1466 | 568.691000 | 1.6881514 | 0.00035638986 | 0.0016521467 |
| sub-03 | ses-01 | partition_irreducibility | 1278 | 380.691000 | 1.1297215 | 0.0010696502 | -0.0039535182 |
| sub-03 | ses-01 | permutation_entropy_n5 | 1058 | 160.691000 | 1.7953922 | 0.0094360648 | -0.0025370884 |
| sub-03 | ses-01 | spectral_entropy_0_5_45 | 1034 | 136.691000 | -1.4685285 | -0.0016377884 | -0.00084801212 |
| sub-03 | ses-01 | top5_variance_fraction | 1466 | 568.691000 | -2.0163784 | -0.00092034563 | -0.0078571424 |
| sub-04 | ses-01 | ar5_prediction_error_v2 | 26 | -1000.446000 | 2.8631548 | -0.089677472 | 0.0013645941 |
| sub-04 | ses-01 | binding_composite | 26 | -1000.446000 | -2.021517 | 0.012214399 | 0.00088024629 |
| sub-04 | ses-01 | integrated_information_proxy | 774 | -252.446000 | 1.0517113 | 0.00028483855 | 0.0025976788 |
| sub-04 | ses-01 | lempel_ziv | 634 | -392.446000 | 2.0123555 | 0.00084466592 | 0.0100234 |
| sub-04 | ses-01 | participation_ratio | 830 | -196.446000 | -2.7149918 | 0.010413302 | -0.00069118713 |
| sub-04 | ses-01 | partition_irreducibility | 938 | -88.446000 | 1.2722819 | 0.00018427955 | 0.00014537126 |
| sub-04 | ses-01 | permutation_entropy_n5 | 26 | -1000.446000 | 2.3227589 | -0.13890229 | 0.0005567417 |
| sub-04 | ses-01 | spectral_entropy_0_5_45 | 1310 | 283.554000 | 3.1205819 | 0.18676501 | -0.00057494459 |
| sub-04 | ses-01 | top5_variance_fraction | 830 | -196.446000 | 2.6759159 | -0.0065531322 | 0.00044932524 |
| sub-07 | ses-01 | ar5_prediction_error_v2 | 1314 | 332.458000 | -5.2236483 | 0.0051286713 | 5.0090817e-06 |
| sub-07 | ses-01 | binding_composite | 1306 | 324.458000 | 3.0634212 | -0.82076025 | -0.00020128821 |
| sub-07 | ses-01 | integrated_information_proxy | 446 | -535.542000 | -2.2480415 | -0.00096523424 | -0.0013210524 |
| sub-07 | ses-01 | lempel_ziv | 446 | -535.542000 | -1.7677202 | -0.00016355799 | -0.0022780938 |
| sub-07 | ses-01 | participation_ratio | 626 | -355.542000 | 1.9626812 | -0.0029509318 | 0.0039891697 |
| sub-07 | ses-01 | partition_irreducibility | 918 | -63.542000 | 1.9477502 | -0.00027727156 | -1.5589688e-05 |
| sub-07 | ses-01 | permutation_entropy_n5 | 766 | -215.542000 | -1.2164557 | -0.00043088935 | -0.0038342281 |
| sub-07 | ses-01 | spectral_entropy_0_5_45 | 222 | -759.542000 | 1.8974127 | 0.0023925599 | -0.00017408497 |
| sub-07 | ses-01 | top5_variance_fraction | 626 | -355.542000 | -2.0982794 | 0.0023749777 | -0.0036790108 |
| sub-08 | ses-01 | ar5_prediction_error_v2 | 42 | -743.033000 | -6.0510822 | 0.44401804 | -4.0015451e-05 |
| sub-08 | ses-01 | binding_composite | 830 | 44.967000 | 1.4806225 | 0.00048988527 | -0.00016910456 |
| sub-08 | ses-01 | integrated_information_proxy | 722 | -63.033000 | 0.9925164 | -0.00034206251 | 0.00023812301 |
| sub-08 | ses-01 | lempel_ziv | 362 | -423.033000 | -2.0094824 | -0.0010706391 | 0.00029936127 |
| sub-08 | ses-01 | participation_ratio | 362 | -423.033000 | -2.0954627 | -0.00052781166 | -0.00018300908 |
| sub-08 | ses-01 | partition_irreducibility | 38 | -747.033000 | -2.6640883 | 0.13198466 | -0.00054776885 |
| sub-08 | ses-01 | permutation_entropy_n5 | 894 | 108.967000 | -2.3406978 | -0.017197726 | 0.00037291672 |
| sub-08 | ses-01 | spectral_entropy_0_5_45 | 386 | -399.033000 | -1.9421642 | -0.0010101043 | 0.001533303 |
| sub-08 | ses-01 | top5_variance_fraction | 830 | 44.967000 | 2.2607682 | -0.0071974369 | 4.2364773e-05 |
| sub-09 | ses-01 | ar5_prediction_error_v2 | 774 | -219.448000 | 4.1727971 | 0.00065621536 | -0.012600873 |
| sub-09 | ses-01 | binding_composite | 790 | -203.448000 | 1.8639962 | -0.0013081553 | 0.00027592916 |
| sub-09 | ses-01 | integrated_information_proxy | 50 | -943.448000 | 1.5411904 | -0.0093372886 | -0.0023358075 |
| sub-09 | ses-01 | lempel_ziv | 46 | -947.448000 | 2.1982964 | 0.028682595 | -0.00092801038 |
| sub-09 | ses-01 | participation_ratio | 646 | -347.448000 | 2.7351404 | 0.0088994952 | 0.01266663 |
| sub-09 | ses-01 | partition_irreducibility | 770 | -223.448000 | 1.6900286 | -0.00053169769 | 0.00071650464 |
| sub-09 | ses-01 | permutation_entropy_n5 | 1382 | 388.552000 | -1.5987711 | 0.0028862291 | 0.00013706474 |
| sub-09 | ses-01 | spectral_entropy_0_5_45 | 46 | -947.448000 | 2.003383 | 0.0088072854 | 0.0014292259 |
| sub-09 | ses-01 | top5_variance_fraction | 774 | -219.448000 | 1.8084684 | -0.0026267435 | -0.0013654329 |
| sub-10 | ses-01 | ar5_prediction_error_v2 | 3038 | 2276.987000 | 3.8715593 | 0.0001001283 | -0.65008929 |
| sub-10 | ses-01 | binding_composite | 3038 | 2276.987000 | -3.0474427 | -0.00016528523 | 0.14435574 |
| sub-10 | ses-01 | integrated_information_proxy | 738 | -23.013000 | 1.7336074 | 0.00012707809 | 0.00073151763 |
| sub-10 | ses-01 | lempel_ziv | 3054 | 2292.987000 | 1.7837672 | -0.00049374927 | -4.0981895e-05 |
| sub-10 | ses-01 | participation_ratio | 762 | 0.987000 | -2.3984735 | -0.0048743749 | 9.514403e-05 |
| sub-10 | ses-01 | partition_irreducibility | 794 | 32.987000 | 1.9151041 | 0.0011295362 | 7.3754633e-05 |
| sub-10 | ses-01 | permutation_entropy_n5 | 650 | -111.013000 | -1.8525636 | 0.00085390949 | 0.00034493358 |
| sub-10 | ses-01 | spectral_entropy_0_5_45 | 3010 | 2248.987000 | 5.1339961 | -0.15359576 | 0.094018607 |
| sub-10 | ses-01 | top5_variance_fraction | 790 | 28.987000 | 2.098561 | 0.00052390324 | -1.820544e-05 |
| sub-11 | ses-01 | ar5_prediction_error_v2 | 262 | — | -4.60718 | -0.62831893 | -0.00025546395 |
| sub-11 | ses-01 | binding_composite | 726 | — | 1.0592248 | -1.5146466e-05 | 0.00021478334 |
| sub-11 | ses-01 | integrated_information_proxy | 214 | — | -1.725348 | -0.0036586849 | -0.00087075316 |
| sub-11 | ses-01 | lempel_ziv | 714 | — | -1.5110443 | 0.0012121855 | -0.00034753653 |
| sub-11 | ses-01 | participation_ratio | 714 | — | -2.0649905 | 0.0014880774 | 0.00013863551 |
| sub-11 | ses-01 | partition_irreducibility | 238 | — | 5.0253932 | 0.0066040651 | -0.22573949 |
| sub-11 | ses-01 | permutation_entropy_n5 | 702 | — | -1.8688348 | 0.00023507116 | 0.00013210232 |
| sub-11 | ses-01 | spectral_entropy_0_5_45 | 502 | — | -1.2664986 | -0.004377344 | -0.00013002028 |
| sub-11 | ses-01 | top5_variance_fraction | 714 | — | 2.1061604 | -0.001013683 | -2.9147352e-05 |
| sub-11 | ses-02 | ar5_prediction_error_v2 | 262 | — | -4.60718 | -0.62831893 | -0.00025546395 |
| sub-11 | ses-02 | binding_composite | 726 | — | 1.0592248 | -1.5146466e-05 | 0.00021478334 |
| sub-11 | ses-02 | integrated_information_proxy | 214 | — | -1.725348 | -0.0036586849 | -0.00087075316 |
| sub-11 | ses-02 | lempel_ziv | 714 | — | -1.5110443 | 0.0012121855 | -0.00034753653 |
| sub-11 | ses-02 | participation_ratio | 714 | — | -2.0649905 | 0.0014880774 | 0.00013863551 |
| sub-11 | ses-02 | partition_irreducibility | 238 | — | 5.0253932 | 0.0066040651 | -0.22573949 |
| sub-11 | ses-02 | permutation_entropy_n5 | 702 | — | -1.8688348 | 0.00023507116 | 0.00013210232 |
| sub-11 | ses-02 | spectral_entropy_0_5_45 | 502 | — | -1.2664986 | -0.004377344 | -0.00013002028 |
| sub-11 | ses-02 | top5_variance_fraction | 714 | — | 2.1061604 | -0.001013683 | -2.9147352e-05 |

Per-window results: `test2_sharp_windows.csv`.

## Group summary

The group includes recordings with both loc and roc; sub-11 has neither. Positive drop_z means the standardized post-change mean is lower than the pre-change mean. Offsets are signed CP time minus loc; absolute offset is proximity.

| Proxy | n | Mean offset (s) | Mean absolute offset (s) | Mean signed drop (z) | Mean absolute change (z) | Drop directions | Rise directions |
|---|---:|---:|---:|---:|---:|---:|---:|
| binding_composite | 7 | 114.480 | 708.121 | -0.0092 | 2.6738 | 3 | 4 |
| participation_ratio | 7 | 21.337 | 399.186 | 0.3710 | 2.1955 | 4 | 3 |
| top5_variance_fraction | 7 | 110.480 | 330.890 | -0.9385 | 2.1141 | 2 | 5 |
| ar5_prediction_error_v2 | 7 | 3.052 | 804.416 | 0.2509 | 4.4842 | 3 | 4 |
| partition_irreducibility | 7 | -216.377 | 334.571 | -0.4871 | 1.7857 | 2 | 5 |
| lempel_ziv | 7 | 204.194 | 860.900 | -0.2694 | 1.8299 | 3 | 4 |
| permutation_entropy_n5 | 7 | 75.623 | 454.766 | 0.8115 | 1.9881 | 5 | 2 |
| spectral_entropy_0_5_45 | 7 | 209.337 | 811.058 | -1.0067 | 2.4663 | 3 | 4 |
| integrated_information_proxy | 7 | -281.520 | 282.860 | -1.1127 | 1.7550 | 1 | 6 |

Paired comparison uses the composite binding series versus each complexity proxy. Effect size is Cohen's dz for paired binding-minus-complexity differences; p is two-sided Wilcoxon signed-rank.

| Complexity proxy | n | Absolute change magnitude difference (binding − proxy, z) | Change dz | Change p | Absolute offset difference (s) | Offset dz | Offset p |
|---|---:|---:|---:|---:|---:|---:|---:|
| lempel_ziv | 7 | 0.8439 | 0.7329 | 0.15625 | -152.779 | -0.3673 | 0.21875 |
| permutation_entropy_n5 | 7 | 0.6857 | 0.6851 | 0.15625 | 253.355 | 0.2958 | 1 |
| spectral_entropy_0_5_45 | 7 | 0.2075 | 0.1283 | 0.8125 | -102.937 | -0.2196 | 0.578125 |
| integrated_information_proxy | 7 | 0.9188 | 2.2964 | 0.015625 | 425.261 | 0.4429 | 0.375 |

Interpretation: the composite binding series changed downward in 3/7 eligible recordings (mean signed drop -0.009 z); its mean absolute offset was 708.1 s. Paired absolute-change magnitude was significant only versus integrated_information_proxy; paired absolute-offset differences were significant versus none (uncorrected two-sided Wilcoxon tests, n up to 7).

## What would have counted against the hypothesis

Evidence against the prediction would include binding change points no closer to loc than the complexity change points; binding changes smaller in absolute standardized magnitude; no consistent binding drop or a rise; complexity proxies changing earlier/closer/more sharply; or paired effects near zero/opposite the predicted direction. PELT identifies statistical mean shifts, not causal transition times.
