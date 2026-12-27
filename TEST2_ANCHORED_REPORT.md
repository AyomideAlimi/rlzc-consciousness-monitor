# TEST2 LOC/ROC-anchored analysis — ds004541

## Event anchors and available subjects

| Subject | LOC onset (s) | LOC sample | ROC onset (s) | ROC sample | ROC − LOC (s) |
|---|---:|---:|---:|---:|---:|
| sub-02 | 895.848000 | 895848 | 1970.693000 | 1970693 | 1074.845 |
| sub-03 | 897.309000 | 897309 | 1456.794000 | 1456794 | 559.485 |
| sub-04 | 1026.446000 | 1026446 | 4773.877000 | 4773877 | 3747.431 |
| sub-07 | 981.542000 | 981542 | 2594.025000 | 2594025 | 1612.483 |
| sub-08 | 785.033000 | 785033 | 2085.152000 | 2085152 | 1300.119 |
| sub-09 | 993.448000 | 993448 | 1366.690000 | 1366690 | 373.242 |
| sub-10 | 761.013000 | 761013 | 3103.811000 | 3103811 | 2342.798 |

Subjects were read from the existing local `data/ds004541/` EDFs only; missing EDFs were skipped and not re-downloaded.
Sub-11 is unanchored: neither available session (ses-01 or ses-02) has a loc or roc event, so it is excluded from LOC/ROC group tests.
No global or PELT change-point method was used.

## Pre-specified windows and processing

- Widths: 30 s and 120 s. Intervals: pre-LOC [LOC−W, LOC), post-LOC [LOC, LOC+W), pre-ROC [ROC−W, ROC), post-ROC [ROC, ROC+W).
- Intervals are clipped to [0, recording duration]. `actual_duration_s` records clipped interval duration; `analyzed_duration_s` and `subwindow_count` record complete, non-overlapping 4 s sub-windows. Any residual <4 s is not analyzed and remains visible as the difference between actual and analyzed duration.
- MNE EDF channels are restricted to EEG channels named in channels.tsv. Conditioning and gate: 50 Hz notch, 0.5 Hz high-pass, demean, then unusable if flat (variance <= max(1e-24 V², 1e-12 × median)) or >10× median. The gate is recomputed per subject.
- Downstream: 500 Hz resampling, 0.5–45 Hz band-pass, common-average reference across gate-usable EEG.
- Each complete 4 s segment uses delay embedding m=10, tau=10 samples at 500 Hz; participation ratio and top-5 variance fraction from the pooled lag-vector covariance spectrum; and a channel-wise AR(5) one-step prediction error with ridge = max(1e-12 × Gram trace, 1e-24).
- `binding_score` is partition irreducibility, the Gaussian log-determinant total correlation across odd-numbered left and even-numbered right electrodes; midline `z` channels are excluded. Lempel–Ziv is normalized LZ-78 phrase count on majority ensemble activity after per-channel positive/negative binarization. Permutation entropy uses order 5, lag 1, channel average, normalized by log2(5!).
- Spectral entropy uses Welch power with nperseg=min(500, 4 s samples), pooled across channels over 0.5–45 Hz and normalized by log2(number of frequency bins). The integrated-information proxy is the nonnegative Gaussian two-signal Phi approximation on mean standardized left/right hemisphere signals, using the same odd/even electrode split.
- `binding_composite` is the mean of recording-standardized participation ratio, top-5 variance, negative AR(5) error, and binding_score. Component z-scales use the available full-recording per-window proxy series from the previous analysis (`test2_sharp_windows.csv`); if unavailable, the composite is left NaN.
- Window proxy means are averages across the 4 s sub-window metric values. For each subject and width, the standardizer is the sample SD pooled across all 4 s sub-window values in the four anchored windows. LOC contrast follows the explicit requested formula pre-LOC minus post-LOC; ROC recovery is post-ROC minus pre-ROC. Positive LOC contrast means a decrease in a higher-is-more-binding proxy. This formula’s positive sign for a decrease conflicts with the prompt’s phrase 'negative drop'; the explicit formula is used consistently.
- Group tests: two-sided one-sample t-tests against zero for signed standardized contrasts; paired two-sided t-tests on absolute standardized binding-composite contrast minus absolute complexity contrast. Cohen's dz is mean paired difference / SD of paired differences. No multiplicity correction.
- Sharpness: separate least-squares slopes over available sub-window centers in the 120 s pre- and post-LOC intervals. Standardized magnitude is |slope_post−slope_pre|×120 / full-recording proxy SD. The 30 s / 120 s sharpness ratio uses native LOC contrasts; signs remain in ratio.
- Baseline: first available 120 s; compared with pre-LOC and post-LOC at each width in `anchored_group.csv` subject rows.

## Per-subject LOC and ROC contrasts

All native and standardized contrasts, direction, baseline comparison, gate counts, window durations, and sub-window counts are in `anchored_group.csv` and `anchored_windows.csv`.

| Subject | Usable EEG / 58 | Flat | >10× median |
|---|---:|---:|---:|
| sub-02 | 42 / 58 | 0 | 16 |
| sub-03 | 40 / 58 | 0 | 18 |
| sub-04 | 39 / 58 | 0 | 19 |
| sub-07 | 41 / 58 | 0 | 17 |
| sub-08 | 37 / 58 | 0 | 21 |
| sub-09 | 37 / 58 | 0 | 21 |
| sub-10 | 38 / 58 | 0 | 20 |

| Subject | W (s) | Proxy | LOC pre−post native | LOC standardized | LOC direction | ROC post−pre native | ROC standardized | ROC direction |
|---|---:|---|---:|---:|---|---:|---:|---|
| sub-02 | 30 | participation_ratio | 0.02741315 | 0.05173 | positive | -0.1418822 | -0.2678 | negative |
| sub-02 | 30 | top5_variance | 0.005923481 | 0.1171 | positive | 0.008068 | 0.1595 | positive |
| sub-02 | 30 | ar5_prediction_error | 4.806178e-13 | 1.239 | positive | 1.831244e-14 | 0.04722 | positive |
| sub-02 | 30 | binding_score | 0.7153913 | 0.45 | positive | 0.6161329 | 0.3876 | positive |
| sub-02 | 30 | binding_composite | 0.07407297 | 0.2953 | positive | 0.07720883 | 0.3078 | positive |
| sub-02 | 30 | lempel_ziv | -0.01488214 | -0.179 | negative | -0.01723195 | -0.2072 | negative |
| sub-02 | 30 | permutation_entropy | 0.0004649111 | 0.01243 | positive | -0.009737934 | -0.2603 | negative |
| sub-02 | 30 | spectral_entropy | -0.01044077 | -0.09087 | negative | -0.04104359 | -0.3572 | negative |
| sub-02 | 30 | integrated_information_proxy | 0.1850004 | 0.4393 | positive | 0.3365297 | 0.799 | positive |
| sub-02 | 120 | participation_ratio | -0.7957145 | -1.502 | negative | -0.01259457 | -0.02377 | negative |
| sub-02 | 120 | top5_variance | 0.07800564 | 1.542 | positive | 0.002888499 | 0.0571 | positive |
| sub-02 | 120 | ar5_prediction_error | -3.113014e-14 | -0.08028 | negative | -1.915005e-13 | -0.4938 | negative |
| sub-02 | 120 | binding_score | 0.2001924 | 0.1259 | positive | -0.1198831 | -0.07541 | negative |
| sub-02 | 120 | binding_composite | 0.09141349 | 0.3644 | positive | 0.01167976 | 0.04656 | positive |
| sub-02 | 120 | lempel_ziv | -0.1239134 | -1.49 | negative | -0.02814551 | -0.3385 | negative |
| sub-02 | 120 | permutation_entropy | -0.0299278 | -0.7999 | negative | -0.03077301 | -0.8225 | negative |
| sub-02 | 120 | spectral_entropy | -0.1365315 | -1.188 | negative | 0.01458319 | 0.1269 | positive |
| sub-02 | 120 | integrated_information_proxy | 0.3686596 | 0.8753 | positive | 0.1191021 | 0.2828 | positive |
| sub-03 | 30 | participation_ratio | 2.799877 | 1.444 | positive | 1.499115 | 0.7734 | positive |
| sub-03 | 30 | top5_variance | -0.1115025 | -1.452 | negative | -0.0425385 | -0.5538 | negative |
| sub-03 | 30 | ar5_prediction_error | 2.358745e-15 | 1.516 | positive | -1.264234e-15 | -0.8126 | negative |
| sub-03 | 30 | binding_score | -1.31719 | -0.5373 | negative | -0.7785583 | -0.3176 | negative |
| sub-03 | 30 | binding_composite | -0.2083751 | -0.7892 | negative | 0.05183975 | 0.1963 | positive |
| sub-03 | 30 | lempel_ziv | 0.07362741 | 0.5917 | positive | 0.07519395 | 0.6043 | positive |
| sub-03 | 30 | permutation_entropy | 0.02539045 | 1.066 | positive | -0.009978419 | -0.419 | negative |
| sub-03 | 30 | spectral_entropy | 0.06662115 | 0.5388 | positive | 0.005941787 | 0.04805 | positive |
| sub-03 | 30 | integrated_information_proxy | -0.5580939 | -1.996 | negative | 0.07271749 | 0.2601 | positive |
| sub-03 | 120 | participation_ratio | 0.9651616 | 0.4979 | positive | 2.468318 | 1.273 | positive |
| sub-03 | 120 | top5_variance | -0.05581589 | -0.7267 | negative | -0.1205224 | -1.569 | negative |
| sub-03 | 120 | ar5_prediction_error | 9.434783e-16 | 0.6064 | positive | 1.006238e-15 | 0.6467 | positive |
| sub-03 | 120 | binding_score | -1.399847 | -0.571 | negative | -1.453637 | -0.593 | negative |
| sub-03 | 120 | binding_composite | -0.2317394 | -0.8776 | negative | -0.2442646 | -0.9251 | negative |
| sub-03 | 120 | lempel_ziv | 0.02777999 | 0.2233 | positive | 0.1670454 | 1.342 | positive |
| sub-03 | 120 | permutation_entropy | 0.03792236 | 1.592 | positive | 0.03202452 | 1.345 | positive |
| sub-03 | 120 | spectral_entropy | 0.01184786 | 0.09581 | positive | 0.1884451 | 1.524 | positive |
| sub-03 | 120 | integrated_information_proxy | -0.5827019 | -2.084 | negative | -0.008487252 | -0.03036 | negative |
| sub-04 | 30 | participation_ratio | -2.08468 | -1.599 | negative | 0.05285577 | 0.04053 | positive |
| sub-04 | 30 | top5_variance | 0.09075426 | 1.41 | positive | -0.003366379 | -0.05231 | negative |
| sub-04 | 30 | ar5_prediction_error | 1.106486e-16 | 0.1371 | positive | 3.016081e-16 | 0.3736 | positive |
| sub-04 | 30 | binding_score | 1.778912 | 1.486 | positive | -0.004005585 | -0.003346 | negative |
| sub-04 | 30 | binding_composite | 0.3108582 | 1.107 | positive | -0.05007207 | -0.1783 | negative |
| sub-04 | 30 | lempel_ziv | -0.09555898 | -0.7055 | negative | -0.01018251 | -0.07518 | negative |
| sub-04 | 30 | permutation_entropy | 0.01066246 | 0.572 | positive | 0.0140538 | 0.7539 | positive |
| sub-04 | 30 | spectral_entropy | -0.1477583 | -1.322 | negative | 0.005069344 | 0.04536 | positive |
| sub-04 | 30 | integrated_information_proxy | -0.2750552 | -0.7523 | negative | 0.02689936 | 0.07357 | positive |
| sub-04 | 120 | participation_ratio | -0.06047178 | -0.04637 | negative | -0.1754265 | -0.1345 | negative |
| sub-04 | 120 | top5_variance | 0.01264941 | 0.1965 | positive | 0.03363992 | 0.5227 | positive |
| sub-04 | 120 | ar5_prediction_error | 2.528957e-16 | 0.3133 | positive | -1.63299e-15 | -2.023 | negative |
| sub-04 | 120 | binding_score | 0.4707465 | 0.3933 | positive | -0.1733513 | -0.1448 | negative |
| sub-04 | 120 | binding_composite | 0.08126577 | 0.2893 | positive | 0.3193981 | 1.137 | positive |
| sub-04 | 120 | lempel_ziv | 0.003838024 | 0.02834 | positive | -0.03509051 | -0.2591 | negative |
| sub-04 | 120 | permutation_entropy | 0.01482893 | 0.7955 | positive | -0.01055937 | -0.5664 | negative |
| sub-04 | 120 | spectral_entropy | -0.09712005 | -0.869 | negative | -0.07440992 | -0.6658 | negative |
| sub-04 | 120 | integrated_information_proxy | -0.09271189 | -0.2536 | negative | 0.1249774 | 0.3418 | positive |
| sub-07 | 30 | participation_ratio | -1.483012 | -0.8668 | negative | 0.06401412 | 0.03742 | positive |
| sub-07 | 30 | top5_variance | 0.05502956 | 0.7121 | positive | -0.007135482 | -0.09233 | negative |
| sub-07 | 30 | ar5_prediction_error | 8.95716e-18 | 0.06508 | positive | -9.350994e-18 | -0.06794 | negative |
| sub-07 | 30 | binding_score | 2.633828 | 1.703 | positive | -0.415961 | -0.269 | negative |
| sub-07 | 30 | binding_composite | 0.2956531 | 1.451 | positive | -0.06481812 | -0.3182 | negative |
| sub-07 | 30 | lempel_ziv | -0.06031181 | -0.3565 | negative | 0.07441068 | 0.4399 | positive |
| sub-07 | 30 | permutation_entropy | -0.005278314 | -0.2194 | negative | -0.001227836 | -0.05105 | negative |
| sub-07 | 30 | spectral_entropy | -0.03997523 | -0.3153 | negative | 0.03796624 | 0.2994 | positive |
| sub-07 | 30 | integrated_information_proxy | 0.317348 | 0.6935 | positive | 0.1856014 | 0.4056 | positive |
| sub-07 | 120 | participation_ratio | 0.8709658 | 0.5091 | positive | 0.04116994 | 0.02406 | positive |
| sub-07 | 120 | top5_variance | -0.02975394 | -0.385 | negative | -0.003574946 | -0.04626 | negative |
| sub-07 | 120 | ar5_prediction_error | -2.034254e-17 | -0.1478 | negative | -7.806338e-17 | -0.5672 | negative |
| sub-07 | 120 | binding_score | -1.147419 | -0.7421 | negative | -0.5804011 | -0.3754 | negative |
| sub-07 | 120 | binding_composite | -0.1160292 | -0.5696 | negative | -0.07225367 | -0.3547 | negative |
| sub-07 | 120 | lempel_ziv | 0.05117366 | 0.3025 | positive | 0.002193157 | 0.01297 | positive |
| sub-07 | 120 | permutation_entropy | 0.01819229 | 0.7563 | positive | -0.002580776 | -0.1073 | negative |
| sub-07 | 120 | spectral_entropy | 0.01900852 | 0.1499 | positive | -0.001901516 | -0.015 | negative |
| sub-07 | 120 | integrated_information_proxy | 0.2927245 | 0.6397 | positive | 0.1684243 | 0.3681 | positive |
| sub-08 | 30 | participation_ratio | -0.7741544 | -0.4013 | negative | -0.1328514 | -0.06887 | negative |
| sub-08 | 30 | top5_variance | 0.02374992 | 0.2539 | positive | 0.002994061 | 0.032 | positive |
| sub-08 | 30 | ar5_prediction_error | 7.572135e-17 | 0.004513 | positive | 5.113456e-17 | 0.003048 | positive |
| sub-08 | 30 | binding_score | -0.2750596 | -0.1626 | negative | 0.2776965 | 0.1641 | positive |
| sub-08 | 30 | binding_composite | -0.06332095 | -0.257 | negative | 0.02251657 | 0.09139 | positive |
| sub-08 | 30 | lempel_ziv | -0.01566541 | -0.08459 | negative | -0.05091257 | -0.2749 | negative |
| sub-08 | 30 | permutation_entropy | 0.02414133 | 0.7611 | positive | -0.01304763 | -0.4113 | negative |
| sub-08 | 30 | spectral_entropy | -0.01673906 | -0.1101 | negative | 0.006726061 | 0.04424 | positive |
| sub-08 | 30 | integrated_information_proxy | -0.1308535 | -0.2593 | negative | 0.4836098 | 0.9582 | positive |
| sub-08 | 120 | participation_ratio | 1.056444 | 0.5477 | positive | 0.0981072 | 0.05086 | positive |
| sub-08 | 120 | top5_variance | -0.05002059 | -0.5346 | negative | -0.0004581255 | -0.004897 | negative |
| sub-08 | 120 | ar5_prediction_error | -1.819449e-14 | -1.084 | negative | 4.807861e-17 | 0.002866 | positive |
| sub-08 | 120 | binding_score | -2.606415 | -1.54 | negative | 0.1608543 | 0.09507 | positive |
| sub-08 | 120 | binding_composite | -0.2760342 | -1.12 | negative | 0.03098996 | 0.1258 | positive |
| sub-08 | 120 | lempel_ziv | 0.08827456 | 0.4766 | positive | 0.01900736 | 0.1026 | positive |
| sub-08 | 120 | permutation_entropy | -0.006408923 | -0.202 | negative | -0.01206443 | -0.3803 | negative |
| sub-08 | 120 | spectral_entropy | 0.06789089 | 0.4466 | positive | 0.03080207 | 0.2026 | positive |
| sub-08 | 120 | integrated_information_proxy | 0.135874 | 0.2692 | positive | 0.1612687 | 0.3195 | positive |
| sub-09 | 30 | participation_ratio | 0.07196247 | 0.1155 | positive | 0.132426 | 0.2126 | positive |
| sub-09 | 30 | top5_variance | -0.009963446 | -0.3153 | negative | 0.02521875 | 0.798 | positive |
| sub-09 | 30 | ar5_prediction_error | 1.106722e-16 | 0.05559 | positive | -4.082732e-15 | -2.051 | negative |
| sub-09 | 30 | binding_score | 0.06638739 | 0.05864 | positive | -0.7289 | -0.6439 | negative |
| sub-09 | 30 | binding_composite | -0.0159147 | -0.07192 | negative | 0.1592391 | 0.7196 | positive |
| sub-09 | 30 | lempel_ziv | 0.002349811 | 0.02139 | positive | -0.03759697 | -0.3423 | negative |
| sub-09 | 30 | permutation_entropy | 0.003208621 | 0.07937 | positive | -0.04252564 | -1.052 | negative |
| sub-09 | 30 | spectral_entropy | -0.01213253 | -0.1054 | negative | -0.06433358 | -0.559 | negative |
| sub-09 | 30 | integrated_information_proxy | -0.1372975 | -0.3479 | negative | 0.4042525 | 1.024 | positive |
| sub-09 | 120 | participation_ratio | 0.622311 | 0.9992 | positive | 0.8415519 | 1.351 | positive |
| sub-09 | 120 | top5_variance | -0.01286289 | -0.407 | negative | -0.01781348 | -0.5637 | negative |
| sub-09 | 120 | ar5_prediction_error | -2.718469e-16 | -0.1365 | negative | -2.251636e-15 | -1.131 | negative |
| sub-09 | 120 | binding_score | -0.7991577 | -0.706 | negative | -1.347303 | -1.19 | negative |
| sub-09 | 120 | binding_composite | -0.06023778 | -0.2722 | negative | -0.04395404 | -0.1986 | negative |
| sub-09 | 120 | lempel_ziv | 0.04623906 | 0.4209 | positive | 0.06707405 | 0.6106 | positive |
| sub-09 | 120 | permutation_entropy | -0.02655073 | -0.6567 | negative | -0.03916229 | -0.9687 | negative |
| sub-09 | 120 | spectral_entropy | 0.04965936 | 0.4315 | positive | 0.0243696 | 0.2118 | positive |
| sub-09 | 120 | integrated_information_proxy | 0.116718 | 0.2958 | positive | 0.2070508 | 0.5247 | positive |
| sub-10 | 30 | participation_ratio | 2.196239 | 1.104 | positive | -0.5508721 | -0.2769 | negative |
| sub-10 | 30 | top5_variance | -0.0795337 | -0.8727 | negative | 0.02578348 | 0.2829 | positive |
| sub-10 | 30 | ar5_prediction_error | -2.648243e-16 | -0.111 | negative | 2.72288e-16 | 0.1142 | positive |
| sub-10 | 30 | binding_score | -0.9185435 | -0.6911 | negative | 0.07021078 | 0.05283 | positive |
| sub-10 | 30 | binding_composite | -0.00736141 | -0.02382 | negative | -0.02690843 | -0.08707 | negative |
| sub-10 | 30 | lempel_ziv | 0.1182738 | 0.7938 | positive | 0.003133081 | 0.02103 | positive |
| sub-10 | 30 | permutation_entropy | 0.001412335 | 0.1244 | positive | -0.004542595 | -0.4003 | negative |
| sub-10 | 30 | spectral_entropy | 0.02238329 | 0.1688 | positive | -0.01024096 | -0.07721 | negative |
| sub-10 | 30 | integrated_information_proxy | -0.1188726 | -0.4048 | negative | 0.1025143 | 0.3491 | positive |
| sub-10 | 120 | participation_ratio | 3.770195 | 1.895 | positive | 0.2036625 | 0.1024 | positive |
| sub-10 | 120 | top5_variance | -0.1574313 | -1.727 | negative | -0.02604758 | -0.2858 | negative |
| sub-10 | 120 | ar5_prediction_error | -7.305444e-16 | -0.3063 | negative | 7.265684e-17 | 0.03046 | positive |
| sub-10 | 120 | binding_score | -2.718575 | -2.045 | negative | 0.1214942 | 0.09141 | positive |
| sub-10 | 120 | binding_composite | -0.1620188 | -0.5243 | negative | -0.04351377 | -0.1408 | negative |
| sub-10 | 120 | lempel_ziv | 0.1579073 | 1.06 | positive | 0.1398137 | 0.9383 | positive |
| sub-10 | 120 | permutation_entropy | 0.01300942 | 1.146 | positive | -0.002623506 | -0.2312 | negative |
| sub-10 | 120 | spectral_entropy | 0.0447392 | 0.3373 | positive | 0.179399 | 1.353 | positive |
| sub-10 | 120 | integrated_information_proxy | -0.4071462 | -1.387 | negative | 0.1864321 | 0.6349 | positive |

## Group one-sample tests

### LOC drops (pre−post)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 7 | -0.02156 | 1.064 | -0.05364 | 0.959 | +4 / -3 |
| 30 | top5_variance | 7 | -0.02094 | 0.9608 | -0.05766 | 0.9559 | +4 / -3 |
| 30 | ar5_prediction_error | 7 | 0.4152 | 0.6666 | 1.648 | 0.1504 | +6 / -1 |
| 30 | binding_score | 7 | 0.3296 | 0.9441 | 0.9236 | 0.3913 | +4 / -3 |
| 30 | binding_composite | 7 | 0.2445 | 0.7847 | 0.8243 | 0.4413 | +3 / -4 |
| 30 | lempel_ziv | 7 | 0.0116 | 0.5234 | 0.05865 | 0.9551 | +3 / -4 |
| 30 | permutation_entropy | 7 | 0.3423 | 0.4642 | 1.951 | 0.09896 | +6 / -1 |
| 30 | spectral_entropy | 7 | -0.1766 | 0.5744 | -0.8136 | 0.447 | +2 / -5 |
| 30 | integrated_information_proxy | 7 | -0.3754 | 0.8748 | -1.136 | 0.2995 | +2 / -5 |
| 120 | participation_ratio | 7 | 0.4145 | 1.037 | 1.057 | 0.331 | +5 / -2 |
| 120 | top5_variance | 7 | -0.2917 | 0.9944 | -0.7763 | 0.4671 | +2 / -5 |
| 120 | ar5_prediction_error | 7 | -0.1194 | 0.5296 | -0.5964 | 0.5727 | +2 / -5 |
| 120 | binding_score | 7 | -0.7265 | 0.8571 | -2.243 | 0.06609 | +2 / -5 |
| 120 | binding_composite | 7 | -0.3872 | 0.5577 | -1.837 | 0.1159 | +2 / -5 |
| 120 | lempel_ziv | 7 | 0.1459 | 0.7897 | 0.4887 | 0.6424 | +6 / -1 |
| 120 | permutation_entropy | 7 | 0.376 | 0.9289 | 1.071 | 0.3254 | +4 / -3 |
| 120 | spectral_entropy | 7 | -0.08517 | 0.6642 | -0.3392 | 0.746 | +5 / -2 |
| 120 | integrated_information_proxy | 7 | -0.2349 | 1.102 | -0.5643 | 0.593 | +4 / -3 |

### ROC recovery (post−pre)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 7 | 0.06435 | 0.3584 | 0.4751 | 0.6515 | +4 / -3 |
| 30 | top5_variance | 7 | 0.08199 | 0.4111 | 0.5276 | 0.6167 | +4 / -3 |
| 30 | ar5_prediction_error | 7 | -0.3419 | 0.8374 | -1.08 | 0.3215 | +4 / -3 |
| 30 | binding_score | 7 | -0.0899 | 0.3443 | -0.6909 | 0.5155 | +3 / -4 |
| 30 | binding_composite | 7 | 0.1045 | 0.3473 | 0.7963 | 0.4562 | +4 / -3 |
| 30 | lempel_ziv | 7 | 0.02366 | 0.3644 | 0.1718 | 0.8692 | +3 / -4 |
| 30 | permutation_entropy | 7 | -0.2628 | 0.5426 | -1.282 | 0.2473 | +1 / -6 |
| 30 | spectral_entropy | 7 | -0.07948 | 0.288 | -0.73 | 0.4929 | +4 / -3 |
| 30 | integrated_information_proxy | 7 | 0.5529 | 0.371 | 3.943 | 0.007602 | +7 / -0 |
| 120 | participation_ratio | 7 | 0.3777 | 0.6431 | 1.554 | 0.1712 | +5 / -2 |
| 120 | top5_variance | 7 | -0.27 | 0.6621 | -1.079 | 0.3221 | +2 / -5 |
| 120 | ar5_prediction_error | 7 | -0.505 | 0.8729 | -1.531 | 0.1767 | +3 / -4 |
| 120 | binding_score | 7 | -0.3132 | 0.4594 | -1.803 | 0.1214 | +2 / -5 |
| 120 | binding_composite | 7 | -0.04425 | 0.6242 | -0.1876 | 0.8574 | +3 / -4 |
| 120 | lempel_ziv | 7 | 0.3442 | 0.6349 | 1.434 | 0.2015 | +5 / -2 |
| 120 | permutation_entropy | 7 | -0.2474 | 0.7665 | -0.8539 | 0.4259 | +1 / -6 |
| 120 | spectral_entropy | 7 | 0.391 | 0.7775 | 1.33 | 0.2317 | +5 / -2 |
| 120 | integrated_information_proxy | 7 | 0.3488 | 0.209 | 4.414 | 0.004498 | +6 / -1 |

## Paired binding-versus-complexity comparisons

Positive mean difference means the absolute binding-composite contrast is larger.

| Contrast | W (s) | Complexity proxy | n | Mean abs difference | dz | t | p |
|---|---:|---|---:|---:|---:|---:|---:|
| LOC drop | 30 | lempel_ziv | 7 | 0.1804 | 0.3285 | 0.8691 | 0.4182 |
| LOC drop | 30 | permutation_entropy | 7 | 0.1658 | 0.2848 | 0.7536 | 0.4796 |
| LOC drop | 30 | spectral_entropy | 7 | 0.192 | 0.4245 | 1.123 | 0.3043 |
| LOC drop | 30 | integrated_information_proxy | 7 | -0.1283 | -0.208 | -0.5503 | 0.602 |
| ROC recovery | 30 | lempel_ziv | 7 | -0.009457 | -0.03749 | -0.09919 | 0.9242 |
| ROC recovery | 30 | permutation_entropy | 7 | -0.207 | -0.7433 | -1.966 | 0.09682 |
| ROC recovery | 30 | spectral_entropy | 7 | 0.06687 | 0.8269 | 2.188 | 0.0713 |
| ROC recovery | 30 | integrated_information_proxy | 7 | -0.2816 | -0.875 | -2.315 | 0.05986 |
| LOC drop | 120 | lempel_ziv | 7 | 0.002298 | 0.003518 | 0.009309 | 0.9929 |
| LOC drop | 120 | permutation_entropy | 7 | -0.2759 | -0.4987 | -1.319 | 0.2352 |
| LOC drop | 120 | spectral_entropy | 7 | 0.07135 | 0.1157 | 0.3062 | 0.7698 |
| LOC drop | 120 | integrated_information_proxy | 7 | -0.2553 | -0.378 | -1 | 0.3559 |
| ROC recovery | 120 | lempel_ziv | 7 | -0.09657 | -0.1721 | -0.4555 | 0.6648 |
| ROC recovery | 120 | permutation_entropy | 7 | -0.2132 | -0.4247 | -1.124 | 0.3041 |
| ROC recovery | 120 | spectral_entropy | 7 | -0.1671 | -0.2908 | -0.7695 | 0.4708 |
| ROC recovery | 120 | integrated_information_proxy | 7 | 0.06092 | 0.1097 | 0.2902 | 0.7815 |

## Sharpness: LOC slope change and 30 s / 120 s ratio

| Measure | Proxy | n | Mean | SD | t | p | Direction count |
|---|---|---:|---:|---:|---:|---:|---:|
| standardized_abs_slope_change | participation_ratio | 7 | 1.766 | 1.396 | 3.347 | 0.01547 | +7 / -0 |
| standardized_abs_slope_change | top5_variance | 7 | 1.839 | 1.665 | 2.922 | 0.02655 | +7 / -0 |
| standardized_abs_slope_change | ar5_prediction_error | 7 | 0.2318 | 0.2228 | 2.753 | 0.03316 | +7 / -0 |
| standardized_abs_slope_change | binding_score | 7 | 1.568 | 1.674 | 2.478 | 0.04791 | +7 / -0 |
| standardized_abs_slope_change | binding_composite | 7 | 1.311 | 1.184 | 2.931 | 0.02626 | +7 / -0 |
| standardized_abs_slope_change | lempel_ziv | 7 | 1.56 | 1.635 | 2.524 | 0.04506 | +7 / -0 |
| standardized_abs_slope_change | permutation_entropy | 7 | 1.751 | 0.9515 | 4.868 | 0.002799 | +7 / -0 |
| standardized_abs_slope_change | spectral_entropy | 7 | 1.596 | 0.9051 | 4.665 | 0.003451 | +7 / -0 |
| standardized_abs_slope_change | integrated_information_proxy | 7 | 1.915 | 1.296 | 3.909 | 0.007901 | +7 / -0 |
| native_LOC_drop_30s_over_120s | participation_ratio | 7 | 5.086 | 13.04 | 1.032 | 0.3417 | +4 / -3 |
| native_LOC_drop_30s_over_120s | top5_variance | 7 | 1.172 | 2.897 | 1.07 | 0.3256 | +5 / -2 |
| native_LOC_drop_30s_over_120s | ar5_prediction_error | 7 | -1.856 | 6.072 | -0.8087 | 0.4496 | +3 / -4 |
| native_LOC_drop_30s_over_120s | binding_score | 7 | 0.9083 | 2.143 | 1.121 | 0.305 | +5 / -2 |
| native_LOC_drop_30s_over_120s | binding_composite | 7 | 0.5037 | 1.868 | 0.7133 | 0.5024 | +6 / -1 |
| native_LOC_drop_30s_over_120s | lempel_ziv | 7 | -3.241 | 9.621 | -0.8911 | 0.4072 | +4 / -3 |
| native_LOC_drop_30s_over_120s | permutation_entropy | 7 | -0.3852 | 1.54 | -0.6618 | 0.5327 | +3 / -4 |
| native_LOC_drop_30s_over_120s | spectral_entropy | 7 | 0.7325 | 2.414 | 0.8027 | 0.4528 | +4 / -3 |
| native_LOC_drop_30s_over_120s | integrated_information_proxy | 7 | 0.5233 | 1.392 | 0.9946 | 0.3583 | +5 / -2 |

### Per-subject 120 s slope sharpness

| Subject | Proxy | Pre slope / s | Post slope / s | Standardized absolute slope change |
|---|---|---:|---:|---:|
| sub-02 | participation_ratio | 0.00087950214 | 0.020658944 | 2.462 |
| sub-02 | top5_variance | 0.00012975278 | -0.0019433564 | 3.384 |
| sub-02 | ar5_prediction_error | 6.6029748e-15 | -1.9090347e-15 | 0.4775 |
| sub-02 | binding_score | 0.033214048 | -0.035301629 | 4.735 |
| sub-02 | binding_composite | 0.0046792629 | -0.0061112172 | 3.556 |
| sub-02 | lempel_ziv | -0.00033025429 | 0.0028692176 | 3.668 |
| sub-02 | permutation_entropy | -0.00036101417 | 0.00088235823 | 3.312 |
| sub-02 | spectral_entropy | -0.00026171408 | 0.0029467584 | 3.044 |
| sub-02 | integrated_information_proxy | 0.0012522468 | -0.0082997821 | 2.827 |
| sub-03 | participation_ratio | 0.028946897 | 0.00035143982 | 2.047 |
| sub-03 | top5_variance | -0.0011333638 | -0.00014274475 | 1.681 |
| sub-03 | ar5_prediction_error | 3.0533539e-17 | 2.1172338e-18 | 0.5934 |
| sub-03 | binding_score | -0.013516727 | 0.013148386 | 1.256 |
| sub-03 | binding_composite | -0.0023431624 | 0.00074593281 | 1.12 |
| sub-03 | lempel_ziv | 0.00072973086 | 8.0200258e-05 | 0.537 |
| sub-03 | permutation_entropy | -0.00018307352 | 0.00012605805 | 1.197 |
| sub-03 | spectral_entropy | 0.00084548373 | 0.0005084271 | 0.2895 |
| sub-03 | integrated_information_proxy | -9.6730939e-05 | 0.0004196258 | 0.1991 |
| sub-04 | participation_ratio | -0.026047134 | -0.020800463 | 0.399 |
| sub-04 | top5_variance | 0.001081867 | 0.00087707104 | 0.3985 |
| sub-04 | ar5_prediction_error | -2.5138557e-18 | -6.5218876e-19 | 0.1308 |
| sub-04 | binding_score | 0.019831111 | 0.014548853 | 0.4125 |
| sub-04 | binding_composite | 0.0038535564 | 0.0027226621 | 0.3784 |
| sub-04 | lempel_ziv | -0.00049278942 | -0.001942188 | 1.517 |
| sub-04 | permutation_entropy | -0.00011299817 | 2.2967299e-05 | 0.7621 |
| sub-04 | spectral_entropy | -0.00038063204 | -0.001684391 | 1.963 |
| sub-04 | integrated_information_proxy | 0.0034848753 | -0.0020363334 | 2.09 |
| sub-07 | participation_ratio | -0.054270324 | -0.014723277 | 2.653 |
| sub-07 | top5_variance | 0.0020541515 | 0.00072896995 | 2.148 |
| sub-07 | ar5_prediction_error | -1.4022173e-19 | 1.2034582e-18 | 0.03347 |
| sub-07 | binding_score | 0.057572664 | 0.017858486 | 2.299 |
| sub-07 | binding_composite | 0.0062996681 | 0.0024943165 | 1.387 |
| sub-07 | lempel_ziv | -0.0023325162 | -0.0018683916 | 0.2744 |
| sub-07 | permutation_entropy | -0.00037790775 | -0.00010711471 | 1.118 |
| sub-07 | spectral_entropy | -0.0022474538 | -0.0009451147 | 1.081 |
| sub-07 | integrated_information_proxy | -0.0017877981 | -0.004788895 | 0.7215 |
| sub-08 | participation_ratio | 0.014246513 | -0.042073588 | 3.93 |
| sub-08 | top5_variance | -0.00062569294 | 0.0021822809 | 4.587 |
| sub-08 | ar5_prediction_error | -3.0264319e-18 | 2.4747425e-16 | 0.2551 |
| sub-08 | binding_score | 5.9084698e-05 | 0.038947711 | 2.134 |
| sub-08 | binding_composite | -4.5098755e-05 | 0.0052379743 | 2.059 |
| sub-08 | lempel_ziv | 0.0030189451 | -0.0030253489 | 4.038 |
| sub-08 | permutation_entropy | -0.00016648471 | 0.00061832083 | 2.607 |
| sub-08 | spectral_entropy | 0.00087162471 | -0.0023469291 | 2.275 |
| sub-08 | integrated_information_proxy | 0.0082884625 | -0.0089933108 | 4.031 |
| sub-09 | participation_ratio | -0.0034296441 | -0.004733439 | 0.08749 |
| sub-09 | top5_variance | 4.5645578e-05 | -0.00017791394 | 0.336 |
| sub-09 | ar5_prediction_error | -5.8709792e-18 | -1.0301817e-18 | 0.09653 |
| sub-09 | binding_score | 0.0082528123 | 0.0082998949 | 0.003344 |
| sub-09 | binding_composite | 0.0011285321 | 5.2032506e-05 | 0.3734 |
| sub-09 | lempel_ziv | -0.00050468223 | -0.00062330542 | 0.07982 |
| sub-09 | permutation_entropy | -0.00032195053 | 0.00039518354 | 2.154 |
| sub-09 | spectral_entropy | 0.00011628832 | -0.0013907883 | 1.151 |
| sub-09 | integrated_information_proxy | 0.0035173952 | -0.0040880239 | 2.171 |
| sub-10 | participation_ratio | -0.028514393 | -0.015952003 | 0.7816 |
| sub-10 | top5_variance | 0.0010678145 | 0.00081723772 | 0.3405 |
| sub-10 | ar5_prediction_error | 4.9341242e-18 | 4.3720366e-18 | 0.03598 |
| sub-10 | binding_score | 0.020501016 | 0.017939422 | 0.1368 |
| sub-10 | binding_composite | 0.00094973358 | 0.0016586053 | 0.304 |
| sub-10 | lempel_ziv | 1.2502702e-05 | -0.00094746084 | 0.8057 |
| sub-10 | permutation_entropy | -0.00020492414 | 2.2302699e-05 | 1.107 |
| sub-10 | spectral_entropy | 0.0001453384 | -0.00073193648 | 1.366 |
| sub-10 | integrated_information_proxy | 0.003945403 | -0.00010622904 | 1.365 |

| Sharpness paired comparison | n | Mean difference | dz | t | p |
|---|---:|---:|---:|---:|---:|
| lempel_ziv | 7 | -0.2488 | -0.2354 | -0.6227 | 0.5564 |
| permutation_entropy | 7 | -0.4397 | -0.617 | -1.632 | 0.1537 |
| spectral_entropy | 7 | -0.2846 | -0.3192 | -0.8446 | 0.4307 |
| integrated_information_proxy | 7 | -0.6037 | -0.4575 | -1.211 | 0.2716 |
| lempel_ziv | 7 | 3.744 | 0.3387 | 0.8962 | 0.4046 |
| permutation_entropy | 7 | 0.8888 | 0.4264 | 1.128 | 0.3024 |
| spectral_entropy | 7 | -0.2288 | -0.1046 | -0.2769 | 0.7912 |
| integrated_information_proxy | 7 | -0.01964 | -0.01147 | -0.03035 | 0.9768 |

## Baseline comparison

| Subject | W (s) | Proxy | First 120 s baseline | Baseline − pre-LOC (native / z) | Baseline − post-LOC (native / z) |
|---|---:|---|---:|---:|---:|
| sub-02 | 30 | participation_ratio | 1.805896 | 0.4960793 / 0.9362 | 0.5234925 / 0.9879 |
| sub-02 | 30 | top5_variance | 0.9517945 | -0.04378785 / -0.8656 | -0.03786437 / -0.7485 |
| sub-02 | 30 | ar5_prediction_error | 2.352624e-12 | 1.357251e-12 / 3.5 | 1.837868e-12 / 4.74 |
| sub-02 | 30 | binding_score | 16.74202 | -0.6959666 / -0.4378 | 0.01942476 / 0.01222 |
| sub-02 | 30 | binding_composite | 0.09677484 | -0.2791013 / -1.113 | -0.2050283 / -0.8174 |
| sub-02 | 30 | lempel_ziv | 0.5958076 | 0.06944997 / 0.8353 | 0.05456783 / 0.6563 |
| sub-02 | 30 | permutation_entropy | 0.4204942 | -0.01074057 / -0.2871 | -0.01027566 / -0.2747 |
| sub-02 | 30 | spectral_entropy | 0.3529291 | 0.07183501 / 0.6252 | 0.06139424 / 0.5343 |
| sub-02 | 30 | integrated_information_proxy | 1.398754 | -0.564021 / -1.339 | -0.3790207 / -0.8999 |
| sub-02 | 120 | participation_ratio | 1.805896 | 0.52841 / 0.9972 | -0.2673046 / -0.5045 |
| sub-02 | 120 | top5_variance | 0.9517945 | -0.03470946 / -0.6861 | 0.04329619 / 0.8559 |
| sub-02 | 120 | ar5_prediction_error | 2.352624e-12 | 1.904898e-12 / 4.912 | 1.873768e-12 / 4.832 |
| sub-02 | 120 | binding_score | 16.74202 | 1.436163 / 0.9034 | 1.636356 / 1.029 |
| sub-02 | 120 | binding_composite | 0.09677484 | 0.003102399 / 0.01237 | 0.09451589 / 0.3768 |
| sub-02 | 120 | lempel_ziv | 0.5958076 | 0.04294932 / 0.5165 | -0.08096404 / -0.9738 |
| sub-02 | 120 | permutation_entropy | 0.4204942 | -0.02589553 / -0.6922 | -0.05582333 / -1.492 |
| sub-02 | 120 | spectral_entropy | 0.3529291 | 0.06224059 / 0.5417 | -0.07429086 / -0.6466 |
| sub-02 | 120 | integrated_information_proxy | 1.398754 | -0.3856478 / -0.9157 | -0.01698823 / -0.04034 |
| sub-03 | 30 | participation_ratio | 4.868617 | -1.781897 / -0.9193 | 1.01798 / 0.5252 |
| sub-03 | 30 | top5_variance | 0.8294691 | 0.1003768 / 1.307 | -0.01112563 / -0.1449 |
| sub-03 | 30 | ar5_prediction_error | 4.827726e-16 | -3.386971e-15 / -2.177 | -1.028226e-15 / -0.6609 |
| sub-03 | 30 | binding_score | 6.838423 | -0.8059299 / -0.3288 | -2.12312 / -0.8661 |
| sub-03 | 30 | binding_composite | -0.07379137 | 0.1572856 / 0.5957 | -0.05108952 / -0.1935 |
| sub-03 | 30 | lempel_ziv | 1.147569 | 0.0086943 / 0.06987 | 0.08232171 / 0.6616 |
| sub-03 | 30 | permutation_entropy | 0.4526562 | 0.03147754 / 1.322 | 0.05686799 / 2.388 |
| sub-03 | 30 | spectral_entropy | 0.8021628 | 0.01175414 / 0.09505 | 0.07837529 / 0.6338 |
| sub-03 | 30 | integrated_information_proxy | 0.6583063 | 0.4800912 / 1.717 | -0.07800266 / -0.279 |
| sub-03 | 120 | participation_ratio | 4.868617 | -0.4072942 / -0.2101 | 0.5578674 / 0.2878 |
| sub-03 | 120 | top5_variance | 0.8294691 | 0.05764589 / 0.7505 | 0.001829998 / 0.02383 |
| sub-03 | 120 | ar5_prediction_error | 4.827726e-16 | -1.630372e-15 / -1.048 | -6.868938e-16 / -0.4415 |
| sub-03 | 120 | binding_score | 6.838423 | -1.211372 / -0.4942 | -2.611219 / -1.065 |
| sub-03 | 120 | binding_composite | -0.07379137 | 0.09507275 / 0.3601 | -0.1366666 / -0.5176 |
| sub-03 | 120 | lempel_ziv | 1.147569 | 0.03655261 / 0.2938 | 0.0643326 / 0.517 |
| sub-03 | 120 | permutation_entropy | 0.4526562 | 0.02358845 / 0.9905 | 0.0615108 / 2.583 |
| sub-03 | 120 | spectral_entropy | 0.8021628 | 0.0348294 / 0.2817 | 0.04667726 / 0.3775 |
| sub-03 | 120 | integrated_information_proxy | 0.6583063 | 0.4390237 / 1.57 | -0.1436782 / -0.514 |
| sub-04 | 30 | participation_ratio | 5.860112 | 3.675761 / 2.819 | 1.59108 / 1.22 |
| sub-04 | 30 | top5_variance | 0.7680178 | -0.1195211 / -1.857 | -0.02876687 / -0.447 |
| sub-04 | 30 | ar5_prediction_error | 5.134223e-15 | 3.190509e-15 / 3.953 | 3.301158e-15 / 4.09 |
| sub-04 | 30 | binding_score | 7.742462 | -2.823382 / -2.359 | -1.04447 / -0.8725 |
| sub-04 | 30 | binding_composite | -0.5113357 | -0.8285459 / -2.95 | -0.5176876 / -1.843 |
| sub-04 | 30 | lempel_ziv | 1.127831 | 0.05631714 / 0.4158 | -0.03924184 / -0.2897 |
| sub-04 | 30 | permutation_entropy | 0.4621643 | 0.0219721 / 1.179 | 0.03263456 / 1.751 |
| sub-04 | 30 | spectral_entropy | 0.7312938 | 0.1034932 / 0.9261 | -0.04426513 / -0.3961 |
| sub-04 | 30 | integrated_information_proxy | 0.09560073 | -0.6068331 / -1.66 | -0.8818884 / -2.412 |
| sub-04 | 120 | participation_ratio | 5.860112 | 2.980471 / 2.286 | 2.919999 / 2.239 |
| sub-04 | 120 | top5_variance | 0.7680178 | -0.09119442 / -1.417 | -0.07854501 / -1.22 |
| sub-04 | 120 | ar5_prediction_error | 5.134223e-15 | 3.115817e-15 / 3.86 | 3.368712e-15 / 4.173 |
| sub-04 | 120 | binding_score | 7.742462 | -2.446473 / -2.044 | -1.975727 / -1.651 |
| sub-04 | 120 | binding_composite | -0.5113357 | -0.751611 / -2.676 | -0.6703452 / -2.386 |
| sub-04 | 120 | lempel_ziv | 1.127831 | 0.04331485 / 0.3198 | 0.04715287 / 0.3481 |
| sub-04 | 120 | permutation_entropy | 0.4621643 | 0.01557045 / 0.8352 | 0.03039938 / 1.631 |
| sub-04 | 120 | spectral_entropy | 0.7312938 | 0.1093484 / 0.9784 | 0.01222838 / 0.1094 |
| sub-04 | 120 | integrated_information_proxy | 0.09560073 | -0.5873054 / -1.606 | -0.6800173 / -1.86 |
| sub-07 | 30 | participation_ratio | 2.052108 | -0.6297984 / -0.3681 | -2.11281 / -1.235 |
| sub-07 | 30 | top5_variance | 0.9580517 | 0.07072618 / 0.9152 | 0.1257557 / 1.627 |
| sub-07 | 30 | ar5_prediction_error | 1.757996e-15 | 1.639177e-15 / 11.91 | 1.648134e-15 / 11.98 |
| sub-07 | 30 | binding_score | 10.2535 | -1.75894 / -1.138 | 0.8748885 / 0.5658 |
| sub-07 | 30 | binding_composite | -0.001166995 | -0.1464254 / -0.7188 | 0.1492277 / 0.7325 |
| sub-07 | 30 | lempel_ziv | 0.7257522 | -0.3669099 / -2.169 | -0.4272217 / -2.526 |
| sub-07 | 30 | permutation_entropy | 0.4613222 | 0.0795278 / 3.306 | 0.07424949 / 3.087 |
| sub-07 | 30 | spectral_entropy | 0.4843164 | -0.1686781 / -1.33 | -0.2086533 / -1.646 |
| sub-07 | 30 | integrated_information_proxy | 0.08598411 | -1.425962 / -3.116 | -1.108614 / -2.423 |
| sub-07 | 120 | participation_ratio | 2.052108 | -2.321453 / -1.357 | -1.450487 / -0.8478 |
| sub-07 | 120 | top5_variance | 0.9580517 | 0.1234237 / 1.597 | 0.09366978 / 1.212 |
| sub-07 | 120 | ar5_prediction_error | 1.757996e-15 | 1.63974e-15 / 11.91 | 1.619397e-15 / 11.77 |
| sub-07 | 120 | binding_score | 10.2535 | 0.8251294 / 0.5336 | -0.3222895 / -0.2084 |
| sub-07 | 120 | binding_composite | -0.001166995 | 0.1066278 / 0.5234 | -0.009401413 / -0.04615 |
| sub-07 | 120 | lempel_ziv | 0.7257522 | -0.4024443 / -2.379 | -0.3512706 / -2.077 |
| sub-07 | 120 | permutation_entropy | 0.4613222 | 0.06468627 / 2.689 | 0.08287856 / 3.446 |
| sub-07 | 120 | spectral_entropy | 0.4843164 | -0.2036205 / -1.606 | -0.184612 / -1.456 |
| sub-07 | 120 | integrated_information_proxy | 0.08598411 | -1.245226 / -2.721 | -0.9525015 / -2.082 |
| sub-08 | 30 | participation_ratio | 3.561057 | -1.678595 / -0.8702 | -2.452749 / -1.272 |
| sub-08 | 30 | top5_variance | 0.8716605 | 0.1068812 / 1.142 | 0.1306311 / 1.396 |
| sub-08 | 30 | ar5_prediction_error | 1.215488e-13 | 1.211836e-13 / 7.223 | 1.212593e-13 / 7.228 |
| sub-08 | 30 | binding_score | 6.776621 | 0.9932672 / 0.5871 | 0.7182076 / 0.4245 |
| sub-08 | 30 | binding_composite | -0.4088552 | -0.02381082 / -0.09665 | -0.08713177 / -0.3537 |
| sub-08 | 30 | lempel_ziv | 1.01269 | -0.2413256 / -1.303 | -0.256991 / -1.388 |
| sub-08 | 30 | permutation_entropy | 0.4697474 | 0.04560579 / 1.438 | 0.06974711 / 2.199 |
| sub-08 | 30 | spectral_entropy | 0.6412957 | -0.1355103 / -0.8913 | -0.1522494 / -1.001 |
| sub-08 | 30 | integrated_information_proxy | 0.1101235 | -0.9203535 / -1.824 | -1.051207 / -2.083 |
| sub-08 | 120 | participation_ratio | 3.561057 | -0.6905295 / -0.358 | 0.3659148 / 0.1897 |
| sub-08 | 120 | top5_variance | 0.8716605 | 0.04267745 / 0.4562 | -0.007343148 / -0.07849 |
| sub-08 | 120 | ar5_prediction_error | 1.215488e-13 | 1.21018e-13 / 7.213 | 1.028235e-13 / 6.129 |
| sub-08 | 120 | binding_score | 6.776621 | 0.9166041 / 0.5417 | -1.689811 / -0.9987 |
| sub-08 | 120 | binding_composite | -0.4088552 | -0.1070762 / -0.4346 | -0.3831104 / -1.555 |
| sub-08 | 120 | lempel_ziv | 1.01269 | -0.1277514 / -0.6898 | -0.03947682 / -0.2132 |
| sub-08 | 120 | permutation_entropy | 0.4697474 | 0.03830572 / 1.208 | 0.0318968 / 1.006 |
| sub-08 | 120 | spectral_entropy | 0.6412957 | -0.08667125 / -0.5701 | -0.01878036 / -0.1235 |
| sub-08 | 120 | integrated_information_proxy | 0.1101235 | -0.5702535 / -1.13 | -0.4343796 / -0.8606 |
| sub-09 | 30 | participation_ratio | 4.021138 | 1.542659 / 2.477 | 1.614622 / 2.593 |
| sub-09 | 30 | top5_variance | 0.8671026 | -0.07739116 / -2.449 | -0.0873546 / -2.764 |
| sub-09 | 30 | ar5_prediction_error | 3.67256e-16 | -1.689564e-16 / -0.08486 | -5.828421e-17 / -0.02928 |
| sub-09 | 30 | binding_score | 7.340467 | -2.38859 / -2.11 | -2.322203 / -2.051 |
| sub-09 | 30 | binding_composite | -0.03969473 | -0.3731071 / -1.686 | -0.3890218 / -1.758 |
| sub-09 | 30 | lempel_ziv | 1.02987 | 0.1032611 / 0.94 | 0.1056109 / 0.9614 |
| sub-09 | 30 | permutation_entropy | 0.4591452 | 0.05701581 / 1.41 | 0.06022444 / 1.49 |
| sub-09 | 30 | spectral_entropy | 0.6293316 | 0.0836034 / 0.7265 | 0.07147087 / 0.621 |
| sub-09 | 30 | integrated_information_proxy | 0.5470352 | -0.07601624 / -0.1926 | -0.2133138 / -0.5406 |
| sub-09 | 120 | participation_ratio | 4.021138 | 1.300544 / 2.088 | 1.922855 / 3.087 |
| sub-09 | 120 | top5_variance | 0.8671026 | -0.0706374 / -2.235 | -0.08350029 / -2.642 |
| sub-09 | 120 | ar5_prediction_error | 3.67256e-16 | -1.252688e-16 / -0.06292 | -3.971156e-16 / -0.1995 |
| sub-09 | 120 | binding_score | 7.340467 | -2.040328 / -1.802 | -2.839486 / -2.508 |
| sub-09 | 120 | binding_composite | -0.03969473 | -0.3360884 / -1.519 | -0.3963261 / -1.791 |
| sub-09 | 120 | lempel_ziv | 1.02987 | 0.06944997 / 0.6322 | 0.115689 / 1.053 |
| sub-09 | 120 | permutation_entropy | 0.4591452 | 0.06293485 / 1.557 | 0.03638413 / 0.9 |
| sub-09 | 120 | spectral_entropy | 0.6293316 | 0.09302399 / 0.8083 | 0.1426833 / 1.24 |
| sub-09 | 120 | integrated_information_proxy | 0.5470352 | -0.1225218 / -0.3105 | -0.005803804 / -0.01471 |
| sub-10 | 30 | participation_ratio | 6.2624 | 0.1342452 / 0.06749 | 2.330484 / 1.172 |
| sub-10 | 30 | top5_variance | 0.7192181 | -0.006903198 / -0.07575 | -0.0864369 / -0.9484 |
| sub-10 | 30 | ar5_prediction_error | 1.823882e-15 | -1.945265e-15 / -0.8156 | -2.210089e-15 / -0.9266 |
| sub-10 | 30 | binding_score | 7.978473 | -2.069199 / -1.557 | -2.987742 / -2.248 |
| sub-10 | 30 | binding_composite | -0.1268921 | 0.02706914 / 0.08759 | 0.01970773 / 0.06377 |
| sub-10 | 30 | lempel_ziv | 1.186498 | -0.04088671 / -0.2744 | 0.07738711 / 0.5194 |
| sub-10 | 30 | permutation_entropy | 0.4723639 | 0.04114694 / 3.626 | 0.04255928 / 3.75 |
| sub-10 | 30 | spectral_entropy | 0.7806034 | -0.03766758 / -0.284 | -0.01528429 / -0.1152 |
| sub-10 | 30 | integrated_information_proxy | 0.1193722 | -0.3717603 / -1.266 | -0.4906329 / -1.671 |
| sub-10 | 120 | participation_ratio | 6.2624 | -0.603615 / -0.3034 | 3.16658 / 1.592 |
| sub-10 | 120 | top5_variance | 0.7192181 | 0.02842553 / 0.3119 | -0.1290058 / -1.416 |
| sub-10 | 120 | ar5_prediction_error | 1.823882e-15 | -1.706343e-15 / -0.7154 | -2.436888e-15 / -1.022 |
| sub-10 | 120 | binding_score | 7.978473 | -1.197097 / -0.9007 | -3.915672 / -2.946 |
| sub-10 | 120 | binding_composite | -0.1268921 | 0.09660238 / 0.3126 | -0.06541638 / -0.2117 |
| sub-10 | 120 | lempel_ziv | 1.186498 | -0.03892853 / -0.2613 | 0.1189788 / 0.7985 |
| sub-10 | 120 | permutation_entropy | 0.4723639 | 0.03178188 / 2.8 | 0.04479131 / 3.947 |
| sub-10 | 120 | spectral_entropy | 0.7806034 | -0.03455894 / -0.2605 | 0.01018026 / 0.07675 |
| sub-10 | 120 | integrated_information_proxy | 0.1193722 | -0.1948694 / -0.6636 | -0.6020156 / -2.05 |

### Per-subject native LOC-drop sharpness ratio

| Subject | Proxy | 30 s LOC drop | 120 s LOC drop | 30 s / 120 s |
|---|---|---:|---:|---:|
| sub-02 | participation_ratio | 0.02741315 | -0.7957145 | -0.03445 |
| sub-02 | top5_variance | 0.005923481 | 0.07800564 | 0.07594 |
| sub-02 | ar5_prediction_error | 4.806178e-13 | -3.113014e-14 | -15.44 |
| sub-02 | binding_score | 0.7153913 | 0.2001924 | 3.574 |
| sub-02 | binding_composite | 0.07407297 | 0.09141349 | 0.8103 |
| sub-02 | lempel_ziv | -0.01488214 | -0.1239134 | 0.1201 |
| sub-02 | permutation_entropy | 0.0004649111 | -0.0299278 | -0.01553 |
| sub-02 | spectral_entropy | -0.01044077 | -0.1365315 | 0.07647 |
| sub-02 | integrated_information_proxy | 0.1850004 | 0.3686596 | 0.5018 |
| sub-03 | participation_ratio | 2.799877 | 0.9651616 | 2.901 |
| sub-03 | top5_variance | -0.1115025 | -0.05581589 | 1.998 |
| sub-03 | ar5_prediction_error | 2.358745e-15 | 9.434783e-16 | 2.5 |
| sub-03 | binding_score | -1.31719 | -1.399847 | 0.941 |
| sub-03 | binding_composite | -0.2083751 | -0.2317394 | 0.8992 |
| sub-03 | lempel_ziv | 0.07362741 | 0.02777999 | 2.65 |
| sub-03 | permutation_entropy | 0.02539045 | 0.03792236 | 0.6695 |
| sub-03 | spectral_entropy | 0.06662115 | 0.01184786 | 5.623 |
| sub-03 | integrated_information_proxy | -0.5580939 | -0.5827019 | 0.9578 |
| sub-04 | participation_ratio | -2.08468 | -0.06047178 | 34.47 |
| sub-04 | top5_variance | 0.09075426 | 0.01264941 | 7.175 |
| sub-04 | ar5_prediction_error | 1.106486e-16 | 2.528957e-16 | 0.4375 |
| sub-04 | binding_score | 1.778912 | 0.4707465 | 3.779 |
| sub-04 | binding_composite | 0.3108582 | 0.08126577 | 3.825 |
| sub-04 | lempel_ziv | -0.09555898 | 0.003838024 | -24.9 |
| sub-04 | permutation_entropy | 0.01066246 | 0.01482893 | 0.719 |
| sub-04 | spectral_entropy | -0.1477583 | -0.09712005 | 1.521 |
| sub-04 | integrated_information_proxy | -0.2750552 | -0.09271189 | 2.967 |
| sub-07 | participation_ratio | -1.483012 | 0.8709658 | -1.703 |
| sub-07 | top5_variance | 0.05502956 | -0.02975394 | -1.849 |
| sub-07 | ar5_prediction_error | 8.95716e-18 | -2.034254e-17 | -0.4403 |
| sub-07 | binding_score | 2.633828 | -1.147419 | -2.295 |
| sub-07 | binding_composite | 0.2956531 | -0.1160292 | -2.548 |
| sub-07 | lempel_ziv | -0.06031181 | 0.05117366 | -1.179 |
| sub-07 | permutation_entropy | -0.005278314 | 0.01819229 | -0.2901 |
| sub-07 | spectral_entropy | -0.03997523 | 0.01900852 | -2.103 |
| sub-07 | integrated_information_proxy | 0.317348 | 0.2927245 | 1.084 |
| sub-08 | participation_ratio | -0.7741544 | 1.056444 | -0.7328 |
| sub-08 | top5_variance | 0.02374992 | -0.05002059 | -0.4748 |
| sub-08 | ar5_prediction_error | 7.572135e-17 | -1.819449e-14 | -0.004162 |
| sub-08 | binding_score | -0.2750596 | -2.606415 | 0.1055 |
| sub-08 | binding_composite | -0.06332095 | -0.2760342 | 0.2294 |
| sub-08 | lempel_ziv | -0.01566541 | 0.08827456 | -0.1775 |
| sub-08 | permutation_entropy | 0.02414133 | -0.006408923 | -3.767 |
| sub-08 | spectral_entropy | -0.01673906 | 0.06789089 | -0.2466 |
| sub-08 | integrated_information_proxy | -0.1308535 | 0.135874 | -0.9631 |
| sub-09 | participation_ratio | 0.07196247 | 0.622311 | 0.1156 |
| sub-09 | top5_variance | -0.009963446 | -0.01286289 | 0.7746 |
| sub-09 | ar5_prediction_error | 1.106722e-16 | -2.718469e-16 | -0.4071 |
| sub-09 | binding_score | 0.06638739 | -0.7991577 | -0.08307 |
| sub-09 | binding_composite | -0.0159147 | -0.06023778 | 0.2642 |
| sub-09 | lempel_ziv | 0.002349811 | 0.04623906 | 0.05082 |
| sub-09 | permutation_entropy | 0.003208621 | -0.02655073 | -0.1208 |
| sub-09 | spectral_entropy | -0.01213253 | 0.04965936 | -0.2443 |
| sub-09 | integrated_information_proxy | -0.1372975 | 0.116718 | -1.176 |
| sub-10 | participation_ratio | 2.196239 | 3.770195 | 0.5825 |
| sub-10 | top5_variance | -0.0795337 | -0.1574313 | 0.5052 |
| sub-10 | ar5_prediction_error | -2.648243e-16 | -7.305444e-16 | 0.3625 |
| sub-10 | binding_score | -0.9185435 | -2.718575 | 0.3379 |
| sub-10 | binding_composite | -0.00736141 | -0.1620188 | 0.04544 |
| sub-10 | lempel_ziv | 0.1182738 | 0.1579073 | 0.749 |
| sub-10 | permutation_entropy | 0.001412335 | 0.01300942 | 0.1086 |
| sub-10 | spectral_entropy | 0.02238329 | 0.0447392 | 0.5003 |
| sub-10 | integrated_information_proxy | -0.1188726 | -0.4071462 | 0.292 |

## Subject processing errors

None.

## Verdict

The prediction is **not supported as a whole** under the specified direction, magnitude, recovery, and sharpness criteria. The criterion requires positive mean binding LOC pre−post and ROC post−pre contrasts at both widths; larger absolute LOC binding contrasts than each complexity proxy at both widths; and larger standardized slope-change and 30 s/120 s ratio than each complexity proxy. See the group tables; small n and proxy definitions limit inference.

## What would have counted against the hypothesis

Evidence against the prediction includes a non-positive group LOC pre−post contrast for binding (under the specified formula), non-positive ROC recovery, binding change magnitude not exceeding complexity proxies, no binding-vs-complexity paired difference, or a smaller 30 s than 120 s contrast/less slope change than complexity. The formula pre−post means the expected sign for a drop in a higher-is-more-binding proxy is positive, despite the prompt’s parenthetical calling it negative.
