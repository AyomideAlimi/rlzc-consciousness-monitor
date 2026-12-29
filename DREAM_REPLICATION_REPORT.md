# Aamodt and Zhang–Wamsley replication results

## Coverage

All replication records were processed: Aamodt evening 158/158; Aamodt morning 97/97; Zhang–Wamsley 308/308. The full Zhang cohort is now included; the earlier 209-record snapshot remains only as a historical intermediate CSV.

| Cohort | Records | Subjects with eligible records | Subjects with both exact report categories | Main window |
|---|---:|---:|---:|---:|
| aamodt_evening | 158/158 | 27 | 6 | 120 s |
| aamodt_morning | 97/97 | 16 | 6 | 120 s |
| zhang_wamsley | 308/308 | 28 | 25 | 30 s |

## Paired report-category results

Experience (report code 2) is compared with no experience (code 0), using equal-weight awakening averages and within-subject paired two-sided t-tests. Holm adjustment is applied separately within each cohort across its 14 proxy comparisons. Positive differences mean the proxy was higher for experience reports. For Zhang–Wamsley, recordings are about 73 s, so 30 s is the eligible window; they cannot satisfy the 120 s eligibility criterion.

| Cohort | Proxy | Paired subjects | Difference (Exp−NoExp) | dz | p | Holm p |
|---|---|---:|---:|---:|---:|---:|
| aamodt_evening | ar5_prediction_error | 6 | 1.572e-07 | 0.4095 | 0.3619 | 1 |
| aamodt_evening | ar5_prediction_error_v2 | 6 | 1.367e-17 | 0.3806 | 0.394 | 1 |
| aamodt_evening | artifact_window_variance_v2 | 6 | 7.529e-11 | 0.4923 | 0.2818 | 1 |
| aamodt_evening | global_pc1_variance | 6 | -0.005613 | -0.4504 | 0.3202 | 1 |
| aamodt_evening | global_synchrony | 6 | -0.00142 | -0.2226 | 0.609 | 1 |
| aamodt_evening | integrated_information_proxy | 6 | 0.04306 | 0.3847 | 0.3893 | 1 |
| aamodt_evening | lempel_ziv | 6 | 0.000928 | 0.02555 | 0.9525 | 1 |
| aamodt_evening | participation_ratio | 6 | 0.05196 | 0.1383 | 0.7486 | 1 |
| aamodt_evening | partition_irreducibility | 6 | -0.1038 | -0.07024 | 0.8701 | 1 |
| aamodt_evening | partition_irreducibility_anatomical | 6 | 0.1825 | 0.08132 | 0.85 | 1 |
| aamodt_evening | partition_irreducibility_odd_even | 6 | -0.1038 | -0.07024 | 0.8701 | 1 |
| aamodt_evening | permutation_entropy_n5 | 6 | 0.002486 | 0.1709 | 0.6929 | 1 |
| aamodt_evening | spectral_entropy_0_5_45 | 6 | 0.00679 | 0.1699 | 0.6946 | 1 |
| aamodt_evening | top5_variance_fraction | 6 | -0.002784 | -0.1705 | 0.6935 | 1 |
| aamodt_morning | ar5_prediction_error | 6 | -8.611e-08 | -0.1556 | 0.7187 | 1 |
| aamodt_morning | ar5_prediction_error_v2 | 6 | 7.418e-18 | 0.6442 | 0.1754 | 1 |
| aamodt_morning | artifact_window_variance_v2 | 6 | -1.106e-11 | -0.1323 | 0.7591 | 1 |
| aamodt_morning | global_pc1_variance | 6 | 0.001043 | 0.05278 | 0.9022 | 1 |
| aamodt_morning | global_synchrony | 6 | 0.0008016 | 0.04997 | 0.9074 | 1 |
| aamodt_morning | integrated_information_proxy | 6 | 0.05448 | 0.6786 | 0.1573 | 1 |
| aamodt_morning | lempel_ziv | 6 | -0.002702 | -0.04992 | 0.9074 | 1 |
| aamodt_morning | participation_ratio | 6 | -0.04153 | -0.09742 | 0.8209 | 1 |
| aamodt_morning | partition_irreducibility | 6 | -0.04724 | -0.01855 | 0.9655 | 1 |
| aamodt_morning | partition_irreducibility_anatomical | 6 | -1.204 | -0.4734 | 0.2986 | 1 |
| aamodt_morning | partition_irreducibility_odd_even | 6 | -0.04724 | -0.01855 | 0.9655 | 1 |
| aamodt_morning | permutation_entropy_n5 | 6 | -0.002782 | -0.1815 | 0.6753 | 1 |
| aamodt_morning | spectral_entropy_0_5_45 | 6 | 0.0003942 | 0.006087 | 0.9887 | 1 |
| aamodt_morning | top5_variance_fraction | 6 | 0.000623 | 0.03061 | 0.9431 | 1 |
| zhang_wamsley | ar5_prediction_error | 25 | 2.511e-08 | 0.4281 | 0.04267 | 0.384 |
| zhang_wamsley | ar5_prediction_error_v2 | 25 | -4.23e-19 | -0.024 | 0.9055 | 1 |
| zhang_wamsley | artifact_window_variance_v2 | 25 | 1.671e-11 | 0.1055 | 0.6027 | 1 |
| zhang_wamsley | global_pc1_variance | 25 | 0.001345 | 0.03406 | 0.8662 | 1 |
| zhang_wamsley | global_synchrony | 25 | 0.005983 | 0.1865 | 0.3603 | 1 |
| zhang_wamsley | integrated_information_proxy | 25 | 0.02038 | 0.1419 | 0.4847 | 1 |
| zhang_wamsley | lempel_ziv | 25 | 0.02685 | 0.3656 | 0.08001 | 0.5833 |
| zhang_wamsley | participation_ratio | 25 | 0.4746 | 0.5969 | 0.00644 | 0.07728 |
| zhang_wamsley | partition_irreducibility | 25 | -1.132 | -0.3751 | 0.07292 | 0.5833 |
| zhang_wamsley | partition_irreducibility_anatomical | 25 | -0.9578 | -0.6419 | 0.003755 | 0.05257 |
| zhang_wamsley | partition_irreducibility_odd_even | 25 | -1.132 | -0.3751 | 0.07292 | 0.5833 |
| zhang_wamsley | permutation_entropy_n5 | 25 | 0.008384 | 0.4583 | 0.031 | 0.31 |
| zhang_wamsley | spectral_entropy_0_5_45 | 25 | 0.03839 | 0.5725 | 0.008584 | 0.09443 |
| zhang_wamsley | top5_variance_fraction | 25 | -0.02471 | -0.6101 | 0.005505 | 0.07157 |

## Interpretation

- aamodt_evening: 6 paired subjects; 0 of 14 proxy tests remain below .05 after Holm correction; smallest unadjusted p=0.2818.
- aamodt_morning: 6 paired subjects; 0 of 14 proxy tests remain below .05 after Holm correction; smallest unadjusted p=0.1573.
- zhang_wamsley: 25 paired subjects; 0 of 14 proxy tests remain below .05 after Holm correction; smallest unadjusted p=0.003755.

Aamodt has only six participants per session cohort with both exact report categories, limiting the strength of the paired replication. Zhang–Wamsley now has 25 paired subjects. Differences are report-associated EEG proxy results, not proof about whether experience was truly absent. The EDF-end alignment remains approximate, not a verified awakening onset; these are not sharp-transition timing tests and none of the proxies directly measures IIT Phi.

## Output files

- `dream_replication_group.csv`: complete cohort-wise paired tests with effect sizes, directions, and Holm-adjusted p-values.
- `dream_multi_windows.csv.gz`: compressed all-cohort per-window proxy rows; decompress with `gzip -dk dream_multi_windows.csv.gz`.
- `dream_replication_partial_group.csv`: earlier 209-record Zhang intermediate snapshot, retained as historical output.
