# Independent report-category replication finding

## Claim

A permutation-entropy proxy trained on Tononi DREAM experience/no-experience reports transferred to Zhang-Wamsley report categories better than chance.

This is a narrow report-category finding. It does **not** establish:

- preserved binding during no-experience reports;
- a binding-folding dissociation;
- that no-experience reports prove an absence of experience;
- a sharp loss or recovery of consciousness;
- direct IIT integration or Phi.

## Fixed validation

The primary proxy was selected before the independent transfer test: `permutation_entropy_n5`.
No proxy was tuned on Zhang-Wamsley.

The Tononi model used:

- common-average reference;
- 120 s windows;
- subject-level equal weighting;
- experience versus no-experience labels;
- standardized one-feature logistic regression.

The fixed Tononi model was then evaluated unchanged on Zhang-Wamsley:

- 30 s windows;
- 308 eligible records;
- 28 subjects;
- 25 subjects contributed both report categories.

## Result

| Result | Value |
|---|---:|
| Independent transfer AUC | 0.6453 |
| Subject-cluster bootstrap 95% CI | 0.5496–0.7465 |
| Paired subject mean difference | 0.00838355 |
| Subjects in positive direction | 18/25 |

The independent AUC and subject-cluster bootstrap indicate evidence of cross-cohort association, but not proof of consciousness mechanisms.

The fixed Tononi 30/9 subject-held-out test gave approximately chance AUC:

| Metric | Tononi held-out AUC |
|---|---:|
| permutation entropy | 0.4899 |
| partition irreducibility | 0.4536 |
| participation ratio | 0.4960 |
| top-5 variance | 0.4748 |
| AR(5) prediction error | 0.4808 |
| spectral entropy | 0.4708 |
| Lempel-Ziv | 0.4647 |

## Interpretation

The strongest defensible positive statement is:

> Permutation entropy showed a statistically directional and cross-cohort report-category association in DREAM data, with the fixed Tononi-to-Zhang transfer exceeding chance.

It would be incorrect to upgrade this result into a binding-preservation claim. The 30/9 Tononi holdout did not generalize, and the Aamodt transfer AUCs were chance or reversed.
