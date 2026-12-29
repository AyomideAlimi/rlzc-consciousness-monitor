# DREAM Kumral fallback analysis

## Status and scope

This analysis uses the accessible Kumral et al. 2023 DREAM Set 19 archive, not Tononi. The full 46.6 GB archive was not stored locally; at most two EDF members were fetched concurrently using HTTP byte ranges and deleted after processing.
The category labels had been read during the access audit before this feature extraction. Therefore the processing was not fully label-blind; the features themselves were computed without selecting parameters by category.

## Parameters fixed before proxy computation

- Source rate 1000 Hz; notch 50 Hz; high-pass 0.5 Hz; resample 500 Hz; band-pass 0.5–45 Hz.
- Gate after notch/high-pass/demean, estimated on the terminal 123 s needed for the anchored windows: flat variance <= max(1e-24 V², 1e-12 × median) or variance > 10× median; report counts per awakening.
- Use the terminal 120 s and terminal 30 s windows, each ending 1.5 s before the EDF file end, as an approximation only. The dataset does not provide exact awakening onset timestamps in Records.csv.
- Non-overlapping subwindows: 30×4 s in a complete 120 s window; 7×4 s and 3×10 s in the 30 s secondary window (the latter uses 30 s, with a final incomplete segment discarded).
- Delay embedding m=10, tau=10 samples at 500 Hz; AR(5) error normalized by mean channel variance. Individual metrics only; no binding composite.
- References: common-average and Cz, using the same quality-gated channel set. If Cz is excluded, the Cz variant is unavailable for that record.
- Anatomical split: standard 10-20 montage coordinates where channel names match; x<0 left, x>0 right, midline/unknown channels excluded. The parity split is also computed by the established proxy.
- Global synchrony: mean absolute off-diagonal channel correlation. Global PC1: first eigenvalue fraction of standardized channel covariance.
- Primary inference: subject-level paired Experience vs No experience tests, two-sided paired t-test and Cohen dz; per-awakening proxy means are equally weighted within subject.

## Data limitations

- Records.csv has 66 records and 19 subjects; categories are 0 No experience, 1 Experience without recall, 2 Experience. The actual table contains codes 0 and 2 only. The dataset description says the files end before awakening but up to 60 s may be missing due to sleep-stage scoring. The requested exact 1.5 s end buffer cannot be verified.
- Perception/Thought 0–5 ratings and an awake/eyes-open reference are absent. The 30-training/9-test classifier is impossible with 19 subjects. No-recall category count is zero in this dataset.
- F1's comparison to a genuinely unbound/wake state, F3's wake sensitivity check, and F6 replication are not estimable in this dataset alone.

## Quality gate

| Subject | Records | Usable channels (range) | Below 32-channel threshold |
|---|---:|---:|---:|
| Sub-001 | 1 | 125–125 | 0 |
| Sub-002 | 3 | 126–128 | 0 |
| Sub-003 | 3 | 125–128 | 0 |
| Sub-004 | 4 | 125–127 | 0 |
| Sub-005 | 4 | 82–122 | 0 |
| Sub-006 | 4 | 120–128 | 0 |
| Sub-007 | 2 | 126–128 | 0 |
| Sub-008 | 3 | 122–127 | 0 |
| Sub-009 | 4 | 114–128 | 0 |
| Sub-010 | 4 | 112–127 | 0 |
| Sub-011 | 5 | 121–128 | 0 |
| Sub-012 | 4 | 118–125 | 0 |
| Sub-013 | 3 | 123–128 | 0 |
| Sub-014 | 4 | 127–128 | 0 |
| Sub-015 | 3 | 112–128 | 0 |
| Sub-016 | 5 | 116–128 | 0 |
| Sub-017 | 4 | 117–128 | 0 |
| Sub-018 | 3 | 123–128 | 0 |
| Sub-019 | 3 | 123–126 | 0 |

## Paired Experience vs No experience results

| Window (s) | Proxy | Paired subjects | Experience mean (SD) | No-experience mean (SD) | Experience − no-experience | dz | t | p | Invariance |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 120 | ar5_prediction_error | 12 | 8.9735e-07 (7.5761e-07) | 6.2061e-07 (4.7594e-07) | 2.0607e-08 | 0.030906 | 0.10706 | 0.91667 | pass |
| 120 | ar5_prediction_error_v2 | 12 | 9.814e-16 (4.5889e-15) | 3.982e-16 (5.5624e-16) | -4.146e-16 | -0.61742 | -2.1388 | 0.055721 | pass |
| 120 | global_pc1_variance | 12 | 0.40551 (0.058776) | 0.40711 (0.042838) | -0.017137 | -0.38224 | -1.3241 | 0.21232 | exploratory |
| 120 | global_synchrony | 12 | 0.42113 (0.046394) | 0.4237 (0.033402) | -0.015313 | -0.40427 | -1.4004 | 0.18896 | exploratory |
| 120 | integrated_information_proxy | 12 | 0.82623 (0.25231) | 0.70877 (0.22599) | 0.094458 | 0.45742 | 1.5845 | 0.14138 | exploratory |
| 120 | lempel_ziv | 12 | 0.92382 (0.099801) | 0.87952 (0.092345) | 0.056928 | 0.52426 | 1.8161 | 0.096681 | exploratory |
| 120 | participation_ratio | 12 | 2.713 (0.76838) | 2.206 (0.44888) | 0.44951 | 0.62938 | 2.1802 | 0.051844 | pass |
| 120 | partition_irreducibility | 12 | 20.167 (3.462) | 21.195 (3.3416) | -1.8828 | -0.71668 | -2.4826 | 0.030431 | pass |
| 120 | partition_irreducibility_anatomical | 12 | 20.875 (3.4855) | 22.162 (3.3845) | -1.9296 | -0.6899 | -2.3899 | 0.035869 | pass |
| 120 | permutation_entropy_n5 | 12 | 0.40198 (0.029928) | 0.39623 (0.019066) | 0.0065541 | 0.36732 | 1.2724 | 0.22946 | pass |
| 120 | spectral_entropy_0_5_45 | 12 | 0.55752 (0.10254) | 0.49127 (0.095995) | 0.060307 | 0.5632 | 1.951 | 0.07699 | pass |
| 120 | top5_variance_fraction | 12 | 0.9287 (0.034254) | 0.95324 (0.021933) | -0.02099 | -0.70056 | -2.4268 | 0.0336 | pass |
| 30 | ar5_prediction_error | 12 | 9.0978e-07 (5.9607e-07) | 7.8265e-07 (5.297e-07) | -9.5903e-08 | -0.11707 | -0.40555 | 0.69285 | pass |
| 30 | ar5_prediction_error_v2 | 12 | 7.3758e-16 (2.5795e-15) | 5.9294e-16 (1.4919e-15) | -7.2209e-16 | -0.35385 | -1.2258 | 0.24588 | pass |
| 30 | global_pc1_variance | 12 | 0.39301 (0.049264) | 0.40895 (0.045805) | -0.042052 | -0.81476 | -2.8224 | 0.016596 | exploratory |
| 30 | global_synchrony | 12 | 0.40954 (0.041791) | 0.42152 (0.033003) | -0.032509 | -0.72815 | -2.5224 | 0.028355 | exploratory |
| 30 | integrated_information_proxy | 12 | 0.78095 (0.25488) | 0.68276 (0.2556) | 0.12326 | 0.45496 | 1.576 | 0.14332 | exploratory |
| 30 | lempel_ziv | 12 | 0.93582 (0.10679) | 0.91512 (0.079251) | 0.043466 | 0.37839 | 1.3108 | 0.21664 | exploratory |
| 30 | participation_ratio | 12 | 2.7388 (0.8299) | 2.3096 (0.37675) | 0.34821 | 0.54105 | 1.8743 | 0.087682 | pass |
| 30 | partition_irreducibility | 12 | 19.778 (3.3264) | 20.045 (2.5941) | -0.76091 | -0.33761 | -1.1695 | 0.26692 | pass |
| 30 | partition_irreducibility_anatomical | 12 | 20.485 (3.3771) | 21.015 (2.7656) | -0.80882 | -0.33044 | -1.1447 | 0.27664 | pass |
| 30 | permutation_entropy_n5 | 12 | 0.40658 (0.032249) | 0.40716 (0.020738) | -0.00059961 | -0.023615 | -0.081804 | 0.93627 | pass |
| 30 | spectral_entropy_0_5_45 | 12 | 0.56697 (0.10775) | 0.51525 (0.075521) | 0.045883 | 0.46294 | 1.6037 | 0.13709 | pass |
| 30 | top5_variance_fraction | 12 | 0.92325 (0.036906) | 0.9479 (0.018562) | -0.026365 | -0.73931 | -2.561 | 0.02647 | pass |

Subject/category awakening-level means and SDs are included in dream_group.csv with `result_level=subject_category`; paired group tests use `result_level=group_paired`.

## Interpretation

At 120 s, nominal uncorrected paired tests among invariance-passing binding candidates with p<0.05: partition_irreducibility: Experience−No-experience=-1.8828, p=0.030431; partition_irreducibility_anatomical: Experience−No-experience=-1.9296, p=0.035869; top5_variance_fraction: Experience−No-experience=-0.02099, p=0.0336.
Among invariance-passing complexity proxies with p<0.05: none.
This does not establish P1: a nonsignificant difference is not an equivalence or non-inferiority test, and no awake/genuinely-unbound reference is present. The invariance-passing binding measures are not directionally uniform; significant effects do not justify treating binding as one validated scalar. Complexity-category effects are not significant on the invariance-passing measures, which does not establish that complexity tracks report. P3 cannot be tested because Perception/Thought ratings are absent. Overall, this fallback dataset does not provide decisive support for the binding–folding dissociation; it yields mixed proxy-specific associations, not a robust demonstration of preserved binding without experience.
P-values are nominal and uncorrected across the multiple proxies and windows.

## Invariance and confound checks

A proxy is marked `pass` for the main interpretation only if its common-average/Cz and 4 s/10 s correlations are each >=0.7; partition proxies also require odd/even vs anatomical r>=0.7. The 0.7 screen is the task's reference-dependence cutoff applied consistently across the other invariance dimensions. Failed measures remain reported as exploratory.
| Proxy | Common-average vs Cz r | 4 s vs 10 s mean r | Paired windows (ref/length) |
|---|---:|---:|---:|
| ar5_prediction_error | 0.97413 | 0.99176 | 1860/66 |
| ar5_prediction_error_v2 | 0.90073 | 1 | 1860/66 |
| global_pc1_variance | 0.21138 | 0.98108 | 1860/66 |
| global_synchrony | 0.29936 | 0.981 | 1860/66 |
| integrated_information_proxy | -0.085187 | 0.96956 | 1860/66 |
| lempel_ziv | 0.54909 | 0.99684 | 1860/66 |
| participation_ratio | 0.91294 | 0.9921 | 1860/66 |
| partition_irreducibility | 0.97633 | 0.97967 | 1860/66 |
| partition_irreducibility_anatomical | 0.96645 | 0.97729 | 1860/66 |
| permutation_entropy_n5 | 0.96838 | 0.99996 | 1860/66 |
| spectral_entropy_0_5_45 | 0.95852 | 0.99512 | 1860/66 |
| top5_variance_fraction | 0.91859 | 0.99435 | 1860/66 |

Odd/even vs anatomical partition correlation: r=0.98091 across 1980 paired 4 s windows.

Median conditioned channel variance by category (artifact proxy, not a motion measure):

| Category | n | Mean variance (V²) | SD |
|---|---:|---:|---:|
| experience | 42 | 2.3271e-09 | 1.0667e-08
| no_experience | 24 | 8.8162e-10 | 8.6411e-10
| without_recall | 0 | nan | NA |

Subject-paired Experience−No-experience median variance difference: -5.7565e-10 V² (n=12, t=-2.375, p=0.036823; unadjusted).

Per-subwindow artifact index (mean channel variance in each conditioned 4 s window), aggregated to awakening before subject-paired tests:

| Window (s) | Experience mean (SD) | No-experience mean (SD) | Paired difference | n subjects | t | p |
|---:|---:|---:|---:|---:|---:|---:|
| 120 | 2.1145e-09 (1.0632e-08) | 5.0741e-10 (5.8651e-10) | -3.9983e-10 | 12 | -2.0972 | 0.059891 |
| 30 | 1.0113e-09 (2.9231e-09) | 4.5064e-10 (6.8462e-10) | -2.7896e-10 | 12 | -2.1234 | 0.057234 |

Channel-quality gate counts and retained-channel variance are available per record in dream_windows.csv. Excluded channels are defined by the pre-specified flat/>10× median variance rule. The label field was known before computation, so these checks are not fully blinded.

## Falsifier status

- F1: not testable against a genuinely unbound/wake reference; within-sleep category contrast reported.
- F2: compare binding and complexity category effects in the group table; this is descriptive.
- F3: not testable; no awake EEG reference.
- F4: check the direction of each paired Experience − No-experience effect; positive means higher Experience.
- F5: channel variance is a coarse artifact proxy, not a motion measure; compare the category means and paired test above. This cannot rule out motion/artifact confounding.
- F6: not testable; Tononi raw EEG was inaccessible and Aamodt/Zhang EEG endpoints returned 403.

## Processing errors

None.

## Outputs

- `dream_windows.csv`: per-awakening, per-subwindow, per-proxy values, gate counts, and per-window variance.
- `dream_group.csv`: subject/category awakening-level means and paired group contrasts for both widths.
- `dream_example_trace.png`: one common-average tail trace; exact awakening time is unavailable.
- `dream_categories.png`: within-proxy standardized category means for binding and complexity candidates.
- Perception/Thought scatter not generated: those ratings are absent from this dataset.
