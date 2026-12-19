# TEST2 graded analysis report V2

## Dataset, anatomical split, and reference

The cached Cambridge dataset contains the same 20 subjects and four ordered conditions as V1.
Channel metadata supplied 91 labels. The anatomical split used standard channel-label laterality where available and the stored EEGLAB chanlocs.Y coordinate for E-numbered electrodes: 41 left, 41 right, 9 midline.
Midline channels were excluded from the hemispheric binding calculations; the single reference channel Cz is midline, so the binding metrics use the 41 left and 41 right lateral channels (82 total) in the inspected montage. The first-half/second-half fallback was not used.
EEGLAB records `EEG/ref` as `averef` (average reference). Consequently, unreferenced raw voltage is not present in the archive. For the V2 binding proxies, the saved data were re-referenced to the single Cz channel, with no additional common-average reference applied. This is a Cz reference of already average-referenced data, not a reconstruction of the original unreferenced signal.
The four binding proxies (participation ratio, top-5 variance, AR(5) prediction error, binding_score) use the Cz-referenced lateral data. Complexity proxies retain the V1 common-average-reference processing, including the existing odd/even covariance split for the integrated-information proxy.
Both non-overlapping 4 s and 10 s windows were calculated at 500 Hz; all other filtering, embedding, metric, behavioral, and subject-aggregation settings were kept as in V1.

## Behavioural summary

| Level | Accuracy (%) | Mean RT (ms) |
|---|---:|---:|
| baseline | 94.75 | 1034.05 |
| mild | 85.75 | 951.1 |
| moderate | 67.125 | 1183.5 |
| recovery | 94 | 855.9 |

The behavioral threshold remains at mild (accuracy 94.75% at baseline to 85.75% at mild).

## Pooled slopes and half-change

Slopes are in each proxy’s native units per ordered condition step, using the same increasing/decreasing isotonic fit selection as V1. V2 half-change is linearly interpolated on the pooled fitted curve; V1 half-change is the nearest measured level reported in the original report.

| Proxy | V1 reported slope / half level | V2 4 s slope / interpolated half | V2 10 s slope / interpolated half |
|---|---:|---|---|
| participation_ratio | 0.0562803 / baseline | 0.100009 / moderate–recovery (3.50) | 0.130634 / moderate–recovery (3.50) |
| top5_variance | -0.00271134 / mild | -0.00608694 / baseline–mild (1.90) | -0.00676647 / baseline–mild (1.95) |
| ar5_prediction_error | 5.15778e-06 / mild | 9.23826e-06 / baseline–mild (1.50) | 6.85524e-06 / baseline–mild (1.50) |
| binding_score | 2.7326e-06 / moderate | 5.90877e-06 / moderate–recovery (3.50) | 5.318e-06 / moderate–recovery (3.50) |
| lempel_ziv | 0.00501326 / mild | -0.00462854 / moderate–recovery (3.50) | -0.00441169 / moderate–recovery (3.50) |
| permutation_entropy | -0.00186048 / baseline | 0.00216659 / baseline–mild (1.50) | 0.00217023 / baseline–mild (1.50) |
| spectral_entropy | -0.00691891 / baseline | -0.01601 / moderate–recovery (3.50) | -0.0199448 / moderate–recovery (3.50) |
| integrated_information_proxy | -0.694944 / mild | 1.64827 / mild–moderate (2.50) | 1.72539 / mild–moderate (2.50) |

| Binding-complexity correlation | V1 4 s | V2 4 s | V2 10 s |
|---|---:|---:|---:|
| Binding_score vs mean z-scored complexity | -0.171477 | -0.276726 | -0.244409 |

## Window and output verification

Processed 20 subjects, 24 subject-condition-window-size summaries, 1132 4 s windows and 454 10 s windows. Analysis errors: none.

## What would have counted against the hypothesis

A behavioral impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.

## Outputs

- graded_subject_level_v2.csv
- graded_windows_v2.csv
