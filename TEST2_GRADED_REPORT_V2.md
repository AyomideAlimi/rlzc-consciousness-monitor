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
| participation_ratio | 0.0562803 / baseline | -0.0386438 / mild–moderate (2.49) | -0.0441195 / mild–moderate (2.46) |
| top5_variance | -0.00271134 / mild | -0.0016262 / moderate–recovery (3.50) | -0.0015172 / moderate–recovery (3.50) |
| ar5_prediction_error | 5.15778e-06 / mild | 4.21807e-05 / moderate–recovery (3.07) | 4.28482e-05 / moderate–recovery (3.13) |
| binding_score | 2.7326e-06 / moderate | -5.0399e-06 / baseline–mild (1.76) | -4.65938e-06 / baseline–mild (1.64) |
| lempel_ziv | 0.00501326 / mild | 0.00692374 / baseline–mild (1.80) | 0.00680186 / baseline–mild (1.77) |
| permutation_entropy | -0.00186048 / baseline | 0.00202356 / baseline–mild (1.67) | 0.00184788 / baseline–mild (1.57) |
| spectral_entropy | -0.00691891 / baseline | 0.0102145 / baseline–mild (1.94) | 0.0104692 / baseline–mild (1.90) |
| integrated_information_proxy | -0.694944 / mild | -0.652947 / moderate–recovery (3.50) | 0.773641 / mild–moderate (2.50) |

| Binding-complexity correlation | V1 4 s | V2 4 s | V2 10 s |
|---|---:|---:|---:|
| Binding_score vs mean z-scored complexity | -0.171477 | -0.186508 | -0.193023 |

## Window and output verification

Processed 20 subjects, 112 subject-condition-window-size summaries, 5406 4 s windows and 2168 10 s windows. Analysis errors: none.

## What would have counted against the hypothesis

A behavioral impairment threshold with binding_score preserved while complexity changes, the reverse dissociation, or a binding–complexity correlation r > 0.8 would count against the framework. These are exploratory criteria, not confirmatory inference.

## Outputs

- graded_subject_level_v2.csv
- graded_windows_v2.csv
