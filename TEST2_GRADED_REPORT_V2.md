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
| participation_ratio | 0.0562803 / baseline | -0.0949117 / moderate–recovery (3.50) | -0.0948473 / moderate–recovery (3.50) |
| top5_variance | -0.00271134 / mild | 0.00795812 / moderate–recovery (3.50) | 0.00818899 / moderate–recovery (3.50) |
| ar5_prediction_error | 5.15778e-06 / mild | -1.55198e-05 / moderate–recovery (3.50) | -1.69407e-05 / moderate–recovery (3.50) |
| binding_score | 2.7326e-06 / moderate | -3.44577e-06 / mild–moderate (2.34) | -3.19581e-06 / mild–moderate (2.48) |
| lempel_ziv | 0.00501326 / mild | 0.00727696 / baseline–mild (1.98) | 0.00740319 / baseline–mild (1.97) |
| permutation_entropy | -0.00186048 / baseline | -0.00504809 / moderate–recovery (3.50) | -0.0052479 / moderate–recovery (3.50) |
| spectral_entropy | -0.00691891 / baseline | -0.0105111 / moderate–recovery (3.50) | -0.0119462 / moderate–recovery (3.50) |
| integrated_information_proxy | -0.694944 / mild | 0.31423 / moderate–recovery (3.50) | 0.27102 / moderate–recovery (3.50) |

| Binding-complexity correlation | V1 4 s | V2 4 s | V2 10 s |
|---|---:|---:|---:|
| Binding_score vs mean z-scored complexity | -0.171477 | -0.621865 | -0.818324 |

## Window and output verification

Processed 20 subjects, 8 subject-condition-window-size summaries, 389 4 s windows and 156 10 s windows. Analysis errors: none.

## What would have counted against the hypothesis

A behavioral impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.

## Outputs

- graded_subject_level_v2.csv
- graded_windows_v2.csv
