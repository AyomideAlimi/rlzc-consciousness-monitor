# Tononi DREAM report-category test

## Scope

Analyzed the Tononi Set 13 cohort only: 287 of 287 EDF records; 39 subjects; report counts `{'experience': 124, 'no_experience': 107, 'without_recall': 56}`; 39 subjects contributed both exact report categories (0 = no experience, 2 = experience).
This is not pooled with Aamodt or Zhang–Wamsley. The report-category comparison is exploratory: labels had been inspected before this run, and the EDF-end alignment is an approximation rather than a verified awakening event.

## Methods

- 50 Hz notch; 0.5 Hz high-pass, demean; resample 500 Hz; 0.5–45 Hz band-pass; common-average reference.
- Quality gate: exclude flat channels (variance <= max(1e-24 V², 1e-12 × median)) or channels above 10× median; usable channels range 177–256 of 256 across records.
- Last 120 s (primary) and 30 s (exploratory) before EDF end minus 1.5 s; non-overlapping 4 s windows; 10 s windows additionally for invariance checks. 120 s windows require at least 90% usable duration.
- Proxies: participation ratio, top-five embedded variance, AR(5) prediction error, partition irreducibility (odd/even and coordinate-based), global synchrony, global PC1 variance, Lempel–Ziv, permutation entropy n=5, spectral entropy, and integrated-information proxy. These are proxies, not direct IIT Phi measurements.
- Equal-weight per-awakening proxy averages; within-subject paired two-sided t-tests; Cohen dz. The primary 120 s p-values are also adjusted with Holm's method across 14 proxy tests; the 30 s and rating analyses are exploratory.

## Primary 120 s paired results

| Proxy | Paired subjects | Experience mean | No-experience mean | Exp−NoExp | dz | t | p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ar5_prediction_error | 39 | 8.4799e-07 | 7.8506e-07 | 1.6835e-07 | 0.56806 | 3.5475 | 0.001053 | 0.012636 |
| ar5_prediction_error_v2 | 39 | 7.684e-17 | 8.0591e-17 | 8.8668e-18 | 0.11871 | 0.74134 | 0.46304 | 0.73274 |
| artifact_window_variance_v2 | 39 | 1.2165e-10 | 1.245e-10 | -9.1191e-12 | -0.14639 | -0.91421 | 0.36637 | 0.73274 |
| global_pc1_variance | 39 | 0.38857 | 0.39407 | -0.011943 | -0.55995 | -3.4969 | 0.0012157 | 0.013373 |
| global_synchrony | 39 | 0.41543 | 0.41993 | -0.012744 | -0.63306 | -3.9535 | 0.00032411 | 0.0042134 |
| integrated_information_proxy | 39 | 0.45828 | 0.48979 | -0.034399 | -0.24835 | -1.5509 | 0.1292 | 0.38761 |
| lempel_ziv | 39 | 0.95966 | 0.94164 | 0.022333 | 0.39714 | 2.4802 | 0.017678 | 0.10607 |
| participation_ratio | 39 | 3.2705 | 3.1413 | 0.13512 | 0.2796 | 1.7461 | 0.088873 | 0.35549 |
| partition_irreducibility | 39 | 116.76 | 115.82 | -4.8171 | -0.53184 | -3.3213 | 0.0019874 | 0.019874 |
| partition_irreducibility_anatomical | 39 | 73.384 | 73.305 | -2.6479 | -0.46646 | -2.9131 | 0.0059644 | 0.044987 |
| partition_irreducibility_odd_even | 39 | 116.76 | 115.82 | -4.8171 | -0.53184 | -3.3213 | 0.0019874 | 0.019874 |
| permutation_entropy_n5 | 39 | 0.40266 | 0.39895 | 0.0081836 | 0.68595 | 4.2837 | 0.00012062 | 0.0016887 |
| spectral_entropy_0_5_45 | 39 | 0.62632 | 0.61716 | 0.020445 | 0.37895 | 2.3666 | 0.023153 | 0.11577 |
| top5_variance_fraction | 39 | 0.91548 | 0.92199 | -0.010528 | -0.47007 | -2.9356 | 0.0056234 | 0.044987 |

## Plain-language takeaway

The EEG measurements did differ between awakenings followed by “experience” and “no experience” reports, but they did not all move in one consistent direction. Some measures often described as binding-related were higher for experience reports, while others were lower; complexity measures also differed. These results therefore do not show that binding is uniquely preserved when people report no experience, nor do they establish the sharp timing claim. Holm-adjusted results are included in `dream_tononi_group.csv`; even adjusted differences are associations with reports, not proof about whether experience was truly absent.

## Key limitations

A “no experience” report is not ground truth proving an absence of experience. A nonsignificant difference is not evidence of equivalence or preservation; no equivalence margin was preregistered. All Tononi recordings are N2 and there is no awake/unbound baseline. The signal ends are used as approximate alignment, and this analysis cannot establish a sharp transition at a verified awakening timestamp. Artifact variance is only a coarse artifact indicator. This single-cohort report-category analysis is not the full multi-cohort or event-aligned sharp-transition test.

## Output files

- `dream_multi_windows.csv`: all Tononi per-window proxy rows (the completed run contains this cohort only).
- `dream_tononi_group.csv`: Tononi paired comparisons, invariance, and rating correlations.
