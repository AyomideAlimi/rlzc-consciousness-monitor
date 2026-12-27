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
- Each complete 4 s segment uses the same participation ratio, top-5 variance fraction, AR(5) one-step prediction error, partition irreducibility, LZ-78, permutation entropy n=5, 0.5–45 Hz spectral entropy, and Gaussian left/right integrated-information proxy as the prior analysis script. `binding_score` is the established `partition_irreducibility` proxy.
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

## Group one-sample tests

### LOC drops (pre−post)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 2 | 0.7481 | 0.9848 | 1.074 | 0.4772 | +2 / -0 |
| 30 | top5_variance | 2 | -0.6673 | 1.109 | -0.8507 | 0.5512 | +1 / -1 |
| 30 | ar5_prediction_error | 2 | 1.378 | 0.1956 | 9.961 | 0.0637 | +2 / -0 |
| 30 | binding_score | 2 | -0.04366 | 0.6981 | -0.08845 | 0.9438 | +1 / -1 |
| 30 | binding_composite | 2 | -0.2469 | 0.7668 | -0.4554 | 0.7279 | +1 / -1 |
| 30 | lempel_ziv | 2 | 0.2064 | 0.545 | 0.5355 | 0.687 | +1 / -1 |
| 30 | permutation_entropy | 2 | 0.5393 | 0.7451 | 1.024 | 0.4926 | +2 / -0 |
| 30 | spectral_entropy | 2 | 0.2239 | 0.4452 | 0.7114 | 0.6064 | +1 / -1 |
| 30 | integrated_information_proxy | 2 | -0.7786 | 1.722 | -0.6393 | 0.6379 | +1 / -1 |
| 120 | participation_ratio | 2 | -0.5019 | 1.414 | -0.502 | 0.7038 | +1 / -1 |
| 120 | top5_variance | 2 | 0.4077 | 1.604 | 0.3594 | 0.7804 | +1 / -1 |
| 120 | ar5_prediction_error | 2 | 0.2631 | 0.4856 | 0.7662 | 0.5838 | +1 / -1 |
| 120 | binding_score | 2 | -0.2226 | 0.4928 | -0.6386 | 0.6382 | +1 / -1 |
| 120 | binding_composite | 2 | -0.2566 | 0.8783 | -0.4132 | 0.7506 | +1 / -1 |
| 120 | lempel_ziv | 2 | -0.6335 | 1.212 | -0.7394 | 0.5947 | +1 / -1 |
| 120 | permutation_entropy | 2 | 0.3962 | 1.692 | 0.3312 | 0.7964 | +1 / -1 |
| 120 | spectral_entropy | 2 | -0.5462 | 0.908 | -0.8508 | 0.5512 | +1 / -1 |
| 120 | integrated_information_proxy | 2 | -0.6046 | 2.093 | -0.4085 | 0.7531 | +1 / -1 |

### ROC recovery (post−pre)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 2 | 0.2528 | 0.7362 | 0.4857 | 0.7122 | +1 / -1 |
| 30 | top5_variance | 2 | -0.1972 | 0.5044 | -0.5528 | 0.6785 | +1 / -1 |
| 30 | ar5_prediction_error | 2 | -0.3827 | 0.608 | -0.8901 | 0.537 | +1 / -1 |
| 30 | binding_score | 2 | 0.03498 | 0.4986 | 0.09922 | 0.937 | +1 / -1 |
| 30 | binding_composite | 2 | 0.2521 | 0.07882 | 4.523 | 0.1385 | +2 / -0 |
| 30 | lempel_ziv | 2 | 0.1985 | 0.5739 | 0.4893 | 0.7103 | +1 / -1 |
| 30 | permutation_entropy | 2 | -0.3396 | 0.1122 | -4.28 | 0.1461 | +0 / -2 |
| 30 | spectral_entropy | 2 | -0.1546 | 0.2866 | -0.7629 | 0.5851 | +1 / -1 |
| 30 | integrated_information_proxy | 2 | 0.5296 | 0.3811 | 1.965 | 0.2996 | +2 / -0 |
| 120 | participation_ratio | 2 | 0.6248 | 0.9173 | 0.9634 | 0.5119 | +1 / -1 |
| 120 | top5_variance | 2 | -0.756 | 1.15 | -0.9298 | 0.5232 | +1 / -1 |
| 120 | ar5_prediction_error | 2 | 0.07645 | 0.8065 | 0.1341 | 0.9152 | +1 / -1 |
| 120 | binding_score | 2 | -0.3342 | 0.366 | -1.291 | 0.4195 | +0 / -2 |
| 120 | binding_composite | 2 | -0.4393 | 0.6871 | -0.9042 | 0.532 | +1 / -1 |
| 120 | lempel_ziv | 2 | 0.502 | 1.189 | 0.5973 | 0.6572 | +1 / -1 |
| 120 | permutation_entropy | 2 | 0.2611 | 1.532 | 0.2409 | 0.8495 | +1 / -1 |
| 120 | spectral_entropy | 2 | 0.8254 | 0.9878 | 1.182 | 0.4471 | +2 / -0 |
| 120 | integrated_information_proxy | 2 | 0.1262 | 0.2214 | 0.8061 | 0.5681 | +1 / -1 |

## Paired binding-versus-complexity comparisons

Positive mean difference means the absolute binding-composite contrast is larger.

| Contrast | W (s) | Complexity proxy | n | Mean abs difference | dz | t | p |
|---|---:|---|---:|---:|---:|---:|---:|
| LOC drop | 30 | lempel_ziv | 2 | 0.1569 | 2.734 | 3.867 | 0.1611 |
| LOC drop | 30 | permutation_entropy | 2 | 0.00293 | 0.0074 | 0.01046 | 0.9933 |
| LOC drop | 30 | spectral_entropy | 2 | 0.2274 | 6.997 | 9.895 | 0.06412 |
| LOC drop | 30 | integrated_information_proxy | 2 | -0.6756 | -0.8986 | -1.271 | 0.4244 |
| ROC recovery | 30 | lempel_ziv | 2 | -0.1537 | -0.4275 | -0.6045 | 0.6538 |
| ROC recovery | 30 | permutation_entropy | 2 | -0.08758 | -0.4584 | -0.6483 | 0.6338 |
| ROC recovery | 30 | spectral_entropy | 2 | 0.04944 | 0.3537 | 0.5002 | 0.7048 |
| ROC recovery | 30 | integrated_information_proxy | 2 | -0.2775 | -0.9182 | -1.299 | 0.4178 |
| LOC drop | 120 | lempel_ziv | 2 | -0.2357 | -0.1873 | -0.2648 | 0.8352 |
| LOC drop | 120 | permutation_entropy | 2 | -0.5751 | -2.913 | -4.119 | 0.1516 |
| LOC drop | 120 | spectral_entropy | 2 | -0.02099 | -0.01849 | -0.02614 | 0.9834 |
| LOC drop | 120 | integrated_information_proxy | 2 | -0.8589 | -1.745 | -2.468 | 0.2451 |
| ROC recovery | 120 | lempel_ziv | 2 | -0.3547 | -3.998 | -5.654 | 0.1114 |
| ROC recovery | 120 | permutation_entropy | 2 | -0.5978 | -2.373 | -3.356 | 0.1844 |
| ROC recovery | 120 | spectral_entropy | 2 | -0.3396 | -0.9263 | -1.31 | 0.4151 |
| ROC recovery | 120 | integrated_information_proxy | 2 | 0.3292 | 0.4117 | 0.5823 | 0.6643 |

## Sharpness: LOC slope change and 30 s / 120 s ratio

| Measure | Proxy | n | Mean | SD | t | p | Direction count |
|---|---|---:|---:|---:|---:|---:|---:|
| standardized_abs_slope_change | participation_ratio | 2 | 2.255 | 0.2931 | 10.88 | 0.05836 | +2 / -0 |
| standardized_abs_slope_change | top5_variance | 2 | 2.532 | 1.204 | 2.973 | 0.2065 | +2 / -0 |
| standardized_abs_slope_change | ar5_prediction_error | 2 | 0.5354 | 0.08192 | 9.244 | 0.0686 | +2 / -0 |
| standardized_abs_slope_change | binding_score | 2 | 2.995 | 2.46 | 1.722 | 0.3349 | +2 / -0 |
| standardized_abs_slope_change | binding_composite | 2 | 2.338 | 1.723 | 1.919 | 0.3058 | +2 / -0 |
| standardized_abs_slope_change | lempel_ziv | 2 | 2.103 | 2.214 | 1.343 | 0.4075 | +2 / -0 |
| standardized_abs_slope_change | permutation_entropy | 2 | 2.254 | 1.496 | 2.131 | 0.2793 | +2 / -0 |
| standardized_abs_slope_change | spectral_entropy | 2 | 1.667 | 1.948 | 1.21 | 0.4396 | +2 / -0 |
| standardized_abs_slope_change | integrated_information_proxy | 2 | 1.513 | 1.858 | 1.152 | 0.4552 | +2 / -0 |
| native_LOC_drop_30s_over_120s | participation_ratio | 2 | 1.433 | 2.076 | 0.9765 | 0.5076 | +1 / -1 |
| native_LOC_drop_30s_over_120s | top5_variance | 2 | 1.037 | 1.359 | 1.079 | 0.4758 | +2 / -0 |
| native_LOC_drop_30s_over_120s | ar5_prediction_error | 2 | -6.469 | 12.68 | -0.7213 | 0.6022 | +1 / -1 |
| native_LOC_drop_30s_over_120s | binding_score | 2 | 2.257 | 1.862 | 1.715 | 0.3361 | +2 / -0 |
| native_LOC_drop_30s_over_120s | binding_composite | 2 | 0.8547 | 0.06284 | 19.24 | 0.03307 | +2 / -0 |
| native_LOC_drop_30s_over_120s | lempel_ziv | 2 | 1.385 | 1.789 | 1.095 | 0.4712 | +2 / -0 |
| native_LOC_drop_30s_over_120s | permutation_entropy | 2 | 0.327 | 0.4844 | 0.9546 | 0.5148 | +1 / -1 |
| native_LOC_drop_30s_over_120s | spectral_entropy | 2 | 2.85 | 3.922 | 1.028 | 0.4913 | +2 / -0 |
| native_LOC_drop_30s_over_120s | integrated_information_proxy | 2 | 0.7298 | 0.3224 | 3.201 | 0.1928 | +2 / -0 |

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

| Sharpness paired comparison | n | Mean difference | dz | t | p |
|---|---:|---:|---:|---:|---:|
| lempel_ziv | 2 | 0.2353 | 0.4788 | 0.6772 | 0.6211 |
| permutation_entropy | 2 | 0.08374 | 0.3688 | 0.5215 | 0.694 |
| spectral_entropy | 2 | 0.6711 | 2.983 | 4.219 | 0.1482 |
| integrated_information_proxy | 2 | 0.8251 | 6.105 | 8.634 | 0.07341 |
| lempel_ziv | 2 | -0.5305 | -0.3073 | -0.4346 | 0.739 |
| permutation_entropy | 2 | 0.5277 | 1.252 | 1.77 | 0.3273 |
| spectral_entropy | 2 | -1.995 | -0.517 | -0.7311 | 0.5981 |
| integrated_information_proxy | 2 | 0.1249 | 0.4814 | 0.6808 | 0.6195 |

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

## Subject processing errors

None.

## Verdict

The prediction is **not supported as a whole** under the specified direction, magnitude, recovery, and sharpness criteria. The criterion requires positive mean binding LOC pre−post and ROC post−pre contrasts at both widths; larger absolute LOC binding contrasts than each complexity proxy at both widths; and larger standardized slope-change and 30 s/120 s ratio than each complexity proxy. See the group tables; small n and proxy definitions limit inference.

## What would have counted against the hypothesis

Evidence against the prediction includes a non-positive group LOC pre−post contrast for binding (under the specified formula), non-positive ROC recovery, binding change magnitude not exceeding complexity proxies, no binding-vs-complexity paired difference, or a smaller 30 s than 120 s contrast/less slope change than complexity. The formula pre−post means the expected sign for a drop in a higher-is-more-binding proxy is positive, despite the prompt’s parenthetical calling it negative.
