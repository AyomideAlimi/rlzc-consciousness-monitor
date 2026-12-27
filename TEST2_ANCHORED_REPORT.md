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
| sub-04 | 39 / 58 | 0 | 19 |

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

## Group one-sample tests

### LOC drops (pre−post)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 3 | -0.03413 | 1.523 | -0.0388 | 0.9726 | +2 / -1 |
| 30 | top5_variance | 3 | 0.02516 | 1.433 | 0.0304 | 0.9785 | +2 / -1 |
| 30 | ar5_prediction_error | 3 | 0.9642 | 0.7295 | 2.289 | 0.1493 | +3 / -0 |
| 30 | binding_score | 3 | 0.4663 | 1.012 | 0.7982 | 0.5085 | +2 / -1 |
| 30 | binding_composite | 3 | 0.2043 | 0.9512 | 0.372 | 0.7456 | +2 / -1 |
| 30 | lempel_ziv | 3 | -0.0976 | 0.6524 | -0.2591 | 0.8198 | +1 / -2 |
| 30 | permutation_entropy | 3 | 0.5502 | 0.5272 | 1.808 | 0.2124 | +3 / -0 |
| 30 | spectral_entropy | 3 | -0.2914 | 0.9465 | -0.5333 | 0.6472 | +1 / -2 |
| 30 | integrated_information_proxy | 3 | -0.7698 | 1.218 | -1.095 | 0.3879 | +1 / -2 |
| 120 | participation_ratio | 3 | -0.35 | 1.034 | -0.5864 | 0.6169 | +1 / -2 |
| 120 | top5_variance | 3 | 0.3373 | 1.141 | 0.5121 | 0.6596 | +2 / -1 |
| 120 | ar5_prediction_error | 3 | 0.2798 | 0.3446 | 1.407 | 0.2948 | +2 / -1 |
| 120 | binding_score | 3 | -0.01728 | 0.4978 | -0.06013 | 0.9575 | +2 / -1 |
| 120 | binding_composite | 3 | -0.07464 | 0.6964 | -0.1856 | 0.8699 | +2 / -1 |
| 120 | lempel_ziv | 3 | -0.4129 | 0.9381 | -0.7623 | 0.5255 | +2 / -1 |
| 120 | permutation_entropy | 3 | 0.5293 | 1.218 | 0.7526 | 0.5302 | +2 / -1 |
| 120 | spectral_entropy | 3 | -0.6538 | 0.6685 | -1.694 | 0.2324 | +1 / -2 |
| 120 | integrated_information_proxy | 3 | -0.4876 | 1.494 | -0.5654 | 0.6288 | +1 / -2 |

### ROC recovery (post−pre)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 3 | 0.1821 | 0.5348 | 0.5896 | 0.6152 | +2 / -1 |
| 30 | top5_variance | 3 | -0.1489 | 0.3663 | -0.7039 | 0.5544 | +1 / -2 |
| 30 | ar5_prediction_error | 3 | -0.1306 | 0.6128 | -0.3691 | 0.7475 | +2 / -1 |
| 30 | binding_score | 3 | 0.02221 | 0.3533 | 0.1089 | 0.9232 | +1 / -2 |
| 30 | binding_composite | 3 | 0.1086 | 0.2546 | 0.7389 | 0.5369 | +2 / -1 |
| 30 | lempel_ziv | 3 | 0.1073 | 0.4355 | 0.4268 | 0.7111 | +1 / -2 |
| 30 | permutation_entropy | 3 | 0.02486 | 0.6363 | 0.06768 | 0.9522 | +1 / -2 |
| 30 | spectral_entropy | 3 | -0.08793 | 0.2332 | -0.6531 | 0.5807 | +2 / -1 |
| 30 | integrated_information_proxy | 3 | 0.3776 | 0.3767 | 1.736 | 0.2247 | +3 / -0 |
| 120 | participation_ratio | 3 | 0.3717 | 0.7829 | 0.8224 | 0.4973 | +1 / -2 |
| 120 | top5_variance | 3 | -0.3298 | 1.098 | -0.5201 | 0.6548 | +2 / -1 |
| 120 | ar5_prediction_error | 3 | -0.6234 | 1.34 | -0.806 | 0.5048 | +1 / -2 |
| 120 | binding_score | 3 | -0.2711 | 0.2809 | -1.671 | 0.2366 | +0 / -3 |
| 120 | binding_composite | 3 | 0.08618 | 1.032 | 0.1447 | 0.8982 | +2 / -1 |
| 120 | lempel_ziv | 3 | 0.2483 | 0.9484 | 0.4535 | 0.6947 | +1 / -2 |
| 120 | permutation_entropy | 3 | -0.01474 | 1.184 | -0.02156 | 0.9848 | +1 / -2 |
| 120 | spectral_entropy | 3 | 0.3283 | 1.109 | 0.513 | 0.659 | +2 / -1 |
| 120 | integrated_information_proxy | 3 | 0.1981 | 0.2 | 1.715 | 0.2284 | +2 / -1 |

## Paired binding-versus-complexity comparisons

Positive mean difference means the absolute binding-composite contrast is larger.

| Contrast | W (s) | Complexity proxy | n | Mean abs difference | dz | t | p |
|---|---:|---|---:|---:|---:|---:|---:|
| LOC drop | 30 | lempel_ziv | 3 | 0.2383 | 1.624 | 2.813 | 0.1066 |
| LOC drop | 30 | permutation_entropy | 3 | 0.1802 | 0.4337 | 0.7512 | 0.5309 |
| LOC drop | 30 | spectral_entropy | 3 | 0.07979 | 0.3108 | 0.5383 | 0.6443 |
| LOC drop | 30 | integrated_information_proxy | 3 | -0.3323 | -0.4166 | -0.7215 | 0.5455 |
| ROC recovery | 30 | lempel_ziv | 3 | -0.06812 | -0.2314 | -0.4008 | 0.7273 |
| ROC recovery | 30 | permutation_entropy | 3 | -0.2503 | -0.8009 | -1.387 | 0.2997 |
| ROC recovery | 30 | spectral_entropy | 3 | 0.07726 | 0.7026 | 1.217 | 0.3477 |
| ROC recovery | 30 | integrated_information_proxy | 3 | -0.1501 | -0.4887 | -0.8464 | 0.4865 |
| LOC drop | 120 | lempel_ziv | 3 | -0.07017 | -0.07504 | -0.13 | 0.9085 |
| LOC drop | 120 | permutation_entropy | 3 | -0.5521 | -3.803 | -6.587 | 0.02228 |
| LOC drop | 120 | spectral_entropy | 3 | -0.2072 | -0.2395 | -0.4149 | 0.7185 |
| LOC drop | 120 | integrated_information_proxy | 3 | -0.5607 | -0.9003 | -1.559 | 0.2593 |
| ROC recovery | 120 | lempel_ziv | 3 | 0.05622 | 0.07868 | 0.1363 | 0.9041 |
| ROC recovery | 120 | permutation_entropy | 3 | -0.2083 | -0.2986 | -0.5172 | 0.6566 |
| ROC recovery | 120 | spectral_entropy | 3 | -0.06932 | -0.1295 | -0.2244 | 0.8433 |
| ROC recovery | 120 | integrated_information_proxy | 3 | 0.4846 | 0.7738 | 1.34 | 0.3121 |

## Sharpness: LOC slope change and 30 s / 120 s ratio

| Measure | Proxy | n | Mean | SD | t | p | Direction count |
|---|---|---:|---:|---:|---:|---:|---:|
| standardized_abs_slope_change | participation_ratio | 3 | 1.636 | 1.091 | 2.597 | 0.1218 | +3 / -0 |
| standardized_abs_slope_change | top5_variance | 3 | 1.821 | 1.498 | 2.106 | 0.1698 | +3 / -0 |
| standardized_abs_slope_change | ar5_prediction_error | 3 | 0.4006 | 0.2407 | 2.882 | 0.1022 | +3 / -0 |
| standardized_abs_slope_change | binding_score | 3 | 2.134 | 2.291 | 1.614 | 0.248 | +3 / -0 |
| standardized_abs_slope_change | binding_composite | 3 | 1.685 | 1.662 | 1.755 | 0.2213 | +3 / -0 |
| standardized_abs_slope_change | lempel_ziv | 3 | 1.907 | 1.602 | 2.062 | 0.1753 | +3 / -0 |
| standardized_abs_slope_change | permutation_entropy | 3 | 1.757 | 1.364 | 2.231 | 0.1554 | +3 / -0 |
| standardized_abs_slope_change | spectral_entropy | 3 | 1.766 | 1.388 | 2.204 | 0.1584 | +3 / -0 |
| standardized_abs_slope_change | integrated_information_proxy | 3 | 1.705 | 1.355 | 2.179 | 0.1612 | +3 / -0 |
| native_LOC_drop_30s_over_120s | participation_ratio | 3 | 12.45 | 19.13 | 1.127 | 0.3768 | +2 / -1 |
| native_LOC_drop_30s_over_120s | top5_variance | 3 | 3.083 | 3.672 | 1.454 | 0.2831 | +3 / -0 |
| native_LOC_drop_30s_over_120s | ar5_prediction_error | 3 | -4.167 | 9.816 | -0.7353 | 0.5387 | +2 / -1 |
| native_LOC_drop_30s_over_120s | binding_score | 3 | 2.764 | 1.583 | 3.026 | 0.09408 | +3 / -0 |
| native_LOC_drop_30s_over_120s | binding_composite | 3 | 1.845 | 1.716 | 1.863 | 0.2036 | +3 / -0 |
| native_LOC_drop_30s_over_120s | lempel_ziv | 3 | -7.376 | 15.23 | -0.839 | 0.4898 | +2 / -1 |
| native_LOC_drop_30s_over_120s | permutation_entropy | 3 | 0.4577 | 0.4106 | 1.931 | 0.1933 | +2 / -1 |
| native_LOC_drop_30s_over_120s | spectral_entropy | 3 | 2.407 | 2.877 | 1.449 | 0.2844 | +3 / -0 |
| native_LOC_drop_30s_over_120s | integrated_information_proxy | 3 | 1.475 | 1.311 | 1.949 | 0.1907 | +3 / -0 |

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

| Sharpness paired comparison | n | Mean difference | dz | t | p |
|---|---:|---:|---:|---:|---:|
| lempel_ziv | 3 | -0.2225 | -0.257 | -0.4452 | 0.6997 |
| permutation_entropy | 3 | -0.07207 | -0.2295 | -0.3975 | 0.7294 |
| spectral_entropy | 3 | -0.08085 | -0.06161 | -0.1067 | 0.9248 |
| integrated_information_proxy | 3 | -0.02033 | -0.01385 | -0.024 | 0.983 |
| lempel_ziv | 3 | 9.221 | 0.5445 | 0.9431 | 0.4452 |
| permutation_entropy | 3 | 1.387 | 0.9137 | 1.583 | 0.2543 |
| spectral_entropy | 3 | -0.5621 | -0.1524 | -0.2639 | 0.8165 |
| integrated_information_proxy | 3 | 0.3694 | 0.8005 | 1.386 | 0.2999 |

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

## Subject processing errors

None.

## Verdict

The prediction is **not supported as a whole** under the specified direction, magnitude, recovery, and sharpness criteria. The criterion requires positive mean binding LOC pre−post and ROC post−pre contrasts at both widths; larger absolute LOC binding contrasts than each complexity proxy at both widths; and larger standardized slope-change and 30 s/120 s ratio than each complexity proxy. See the group tables; small n and proxy definitions limit inference.

## What would have counted against the hypothesis

Evidence against the prediction includes a non-positive group LOC pre−post contrast for binding (under the specified formula), non-positive ROC recovery, binding change magnitude not exceeding complexity proxies, no binding-vs-complexity paired difference, or a smaller 30 s than 120 s contrast/less slope change than complexity. The formula pre−post means the expected sign for a drop in a higher-is-more-binding proxy is positive, despite the prompt’s parenthetical calling it negative.
