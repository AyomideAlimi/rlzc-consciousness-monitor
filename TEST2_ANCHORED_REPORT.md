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

## Group one-sample tests

### LOC drops (pre−post)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 1 | 0.05173 | — | — | — | +1 / -0 |
| 30 | top5_variance | 1 | 0.1171 | — | — | — | +1 / -0 |
| 30 | ar5_prediction_error | 1 | 1.239 | — | — | — | +1 / -0 |
| 30 | binding_score | 1 | 0.45 | — | — | — | +1 / -0 |
| 30 | binding_composite | 1 | 0.2953 | — | — | — | +1 / -0 |
| 30 | lempel_ziv | 1 | -0.179 | — | — | — | +0 / -1 |
| 30 | permutation_entropy | 1 | 0.01243 | — | — | — | +1 / -0 |
| 30 | spectral_entropy | 1 | -0.09087 | — | — | — | +0 / -1 |
| 30 | integrated_information_proxy | 1 | 0.4393 | — | — | — | +1 / -0 |
| 120 | participation_ratio | 1 | -1.502 | — | — | — | +0 / -1 |
| 120 | top5_variance | 1 | 1.542 | — | — | — | +1 / -0 |
| 120 | ar5_prediction_error | 1 | -0.08028 | — | — | — | +0 / -1 |
| 120 | binding_score | 1 | 0.1259 | — | — | — | +1 / -0 |
| 120 | binding_composite | 1 | 0.3644 | — | — | — | +1 / -0 |
| 120 | lempel_ziv | 1 | -1.49 | — | — | — | +0 / -1 |
| 120 | permutation_entropy | 1 | -0.7999 | — | — | — | +0 / -1 |
| 120 | spectral_entropy | 1 | -1.188 | — | — | — | +0 / -1 |
| 120 | integrated_information_proxy | 1 | 0.8753 | — | — | — | +1 / -0 |

### ROC recovery (post−pre)

| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |
|---:|---|---:|---:|---:|---:|---:|---:|
| 30 | participation_ratio | 1 | -0.2678 | — | — | — | +0 / -1 |
| 30 | top5_variance | 1 | 0.1595 | — | — | — | +1 / -0 |
| 30 | ar5_prediction_error | 1 | 0.04722 | — | — | — | +1 / -0 |
| 30 | binding_score | 1 | 0.3876 | — | — | — | +1 / -0 |
| 30 | binding_composite | 1 | 0.3078 | — | — | — | +1 / -0 |
| 30 | lempel_ziv | 1 | -0.2072 | — | — | — | +0 / -1 |
| 30 | permutation_entropy | 1 | -0.2603 | — | — | — | +0 / -1 |
| 30 | spectral_entropy | 1 | -0.3572 | — | — | — | +0 / -1 |
| 30 | integrated_information_proxy | 1 | 0.799 | — | — | — | +1 / -0 |
| 120 | participation_ratio | 1 | -0.02377 | — | — | — | +0 / -1 |
| 120 | top5_variance | 1 | 0.0571 | — | — | — | +1 / -0 |
| 120 | ar5_prediction_error | 1 | -0.4938 | — | — | — | +0 / -1 |
| 120 | binding_score | 1 | -0.07541 | — | — | — | +0 / -1 |
| 120 | binding_composite | 1 | 0.04656 | — | — | — | +1 / -0 |
| 120 | lempel_ziv | 1 | -0.3385 | — | — | — | +0 / -1 |
| 120 | permutation_entropy | 1 | -0.8225 | — | — | — | +0 / -1 |
| 120 | spectral_entropy | 1 | 0.1269 | — | — | — | +1 / -0 |
| 120 | integrated_information_proxy | 1 | 0.2828 | — | — | — | +1 / -0 |

## Paired binding-versus-complexity comparisons

Positive mean difference means the absolute binding-composite contrast is larger.

| Contrast | W (s) | Complexity proxy | n | Mean abs difference | dz | t | p |
|---|---:|---|---:|---:|---:|---:|---:|
| LOC drop | 30 | lempel_ziv | 1 | 0.1163 | — | — | — |
| LOC drop | 30 | permutation_entropy | 1 | 0.2829 | — | — | — |
| LOC drop | 30 | spectral_entropy | 1 | 0.2044 | — | — | — |
| LOC drop | 30 | integrated_information_proxy | 1 | -0.144 | — | — | — |
| ROC recovery | 30 | lempel_ziv | 1 | 0.1005 | — | — | — |
| ROC recovery | 30 | permutation_entropy | 1 | 0.04751 | — | — | — |
| ROC recovery | 30 | spectral_entropy | 1 | -0.0494 | — | — | — |
| ROC recovery | 30 | integrated_information_proxy | 1 | -0.4912 | — | — | — |
| LOC drop | 120 | lempel_ziv | 1 | -1.126 | — | — | — |
| LOC drop | 120 | permutation_entropy | 1 | -0.4355 | — | — | — |
| LOC drop | 120 | spectral_entropy | 1 | -0.8238 | — | — | — |
| LOC drop | 120 | integrated_information_proxy | 1 | -0.5109 | — | — | — |
| ROC recovery | 120 | lempel_ziv | 1 | -0.2919 | — | — | — |
| ROC recovery | 120 | permutation_entropy | 1 | -0.776 | — | — | — |
| ROC recovery | 120 | spectral_entropy | 1 | -0.08036 | — | — | — |
| ROC recovery | 120 | integrated_information_proxy | 1 | -0.2362 | — | — | — |

## Sharpness: LOC slope change and 30 s / 120 s ratio

| Measure | Proxy | n | Mean | SD | t | p | Direction count |
|---|---|---:|---:|---:|---:|---:|---:|
| standardized_abs_slope_change | participation_ratio | 1 | 2.462 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | top5_variance | 1 | 3.384 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | ar5_prediction_error | 1 | 0.4775 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | binding_score | 1 | 4.735 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | binding_composite | 1 | 3.556 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | lempel_ziv | 1 | 3.668 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | permutation_entropy | 1 | 3.312 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | spectral_entropy | 1 | 3.044 | — | — | — | +1 / -0 |
| standardized_abs_slope_change | integrated_information_proxy | 1 | 2.827 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | participation_ratio | 1 | -0.03445 | — | — | — | +0 / -1 |
| native_LOC_drop_30s_over_120s | top5_variance | 1 | 0.07594 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | ar5_prediction_error | 1 | -15.44 | — | — | — | +0 / -1 |
| native_LOC_drop_30s_over_120s | binding_score | 1 | 3.574 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | binding_composite | 1 | 0.8103 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | lempel_ziv | 1 | 0.1201 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | permutation_entropy | 1 | -0.01553 | — | — | — | +0 / -1 |
| native_LOC_drop_30s_over_120s | spectral_entropy | 1 | 0.07647 | — | — | — | +1 / -0 |
| native_LOC_drop_30s_over_120s | integrated_information_proxy | 1 | 0.5018 | — | — | — | +1 / -0 |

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

| Sharpness paired comparison | n | Mean difference | dz | t | p |
|---|---:|---:|---:|---:|---:|
| lempel_ziv | 1 | -0.1122 | — | — | — |
| permutation_entropy | 1 | 0.2443 | — | — | — |
| spectral_entropy | 1 | 0.5121 | — | — | — |
| integrated_information_proxy | 1 | 0.7295 | — | — | — |
| lempel_ziv | 1 | 0.6902 | — | — | — |
| permutation_entropy | 1 | 0.8258 | — | — | — |
| spectral_entropy | 1 | 0.7338 | — | — | — |
| integrated_information_proxy | 1 | 0.3085 | — | — | — |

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

## Subject processing errors

None.

## Verdict

The prediction is **not supported as a whole** under the specified direction, magnitude, recovery, and sharpness criteria. The criterion requires positive mean binding LOC pre−post and ROC post−pre contrasts at both widths; larger absolute LOC binding contrasts than each complexity proxy at both widths; and larger standardized slope-change and 30 s/120 s ratio than each complexity proxy. See the group tables; small n and proxy definitions limit inference.

## What would have counted against the hypothesis

Evidence against the prediction includes a non-positive group LOC pre−post contrast for binding (under the specified formula), non-positive ROC recovery, binding change magnitude not exceeding complexity proxies, no binding-vs-complexity paired difference, or a smaller 30 s than 120 s contrast/less slope change than complexity. The formula pre−post means the expected sign for a drop in a higher-is-more-binding proxy is positive, despite the prompt’s parenthetical calling it negative.
