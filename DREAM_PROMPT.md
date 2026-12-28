Read TEST2_REPORT.md, TEST2_GRADED_REPORT_V2.md, and the strategic assessment already in the repo (if not present, save this message as DREAM_PROMPT.md and commit it).

Before doing anything else, save this full message to DREAM_PROMPT.md in the repository root, commit, and push.

TASK — binding–folding dissociation on the DREAM database.

THE PREDICTION BEING TESTED

The framework says: constitutive binding (a single, indivisible global Inside) and folding (that Inside being present to itself, i.e. self-report/reflection) are two separable conditions. Therefore binding and report can come apart. Specifically:

P1 (the dissociation): in pre-awakening windows where the subject reports NO experience, the binding proxy is preserved — it does not drop to the level of genuinely unbound states — while the report (folding) is absent.
P2: complexity proxies track the report, not the binding. Where binding is preserved and report absent, complexity should decline or differ from binding.
P3: graded report measures (Perception 0–5, Thought 0–5) should correlate with folding, and binding should remain high across the graded range.

IIT cannot make P1: it has one variable, and if consciousness is absent, integration is absent. A preserved binding with absent report is the discriminating result.

FALSIFIERS — state these before running anything

F1: binding drops in "No experience" awakenings to the same level as in genuinely unbound/unconscious states → binding tracks report, not preserved. Prediction fails.
F2: binding and complexity show identical changes across report categories → no dissociation.
F3: binding is flat across all awakenings, including wake → the measure is insensitive.
F4: binding is higher in "No experience" than in "Experience" → wrong direction.
F5: binding tracks arousal/motion/artefact rather than report → confound. Check by comparing a motion/artefact index across categories.
F6: the result replicates only in the dataset where it was found and fails in the others → not a robust effect.

DATA

DREAM database open subsets (Monash Bridges / Figshare):
- Tononi Serial Awakenings (Set 13): 39 subjects, 257 channels, 500 Hz, 287 awakenings, report labels Experience / No experience / Without recall, plus Perception and Thought ratings (0–5) in AdditionalData.csv. Pre-awakening window: fixed 120 s ending at the provoked awakening.
- Aamodt Evening Sleep (Set 17) and Aamodt Morning Sleep (Set 18): 62 ch, 1000 Hz, 27 and 16 subjects, 158 and 97 awakenings, same report label scheme.
- Zhang & Wamsley 2019 (Set 1): 58 ch, 400 Hz, 28 subjects, 308 awakenings.
- Kumral et al. 2023 (Set 19): 128 ch, 1000 Hz, 19 subjects, 66 records.

Start with Tononi. After Tononi, replicate on Aamodt and Zhang & Wamsley (independent datasets). If those two are unavailable, use Kumral.

ACQUISITION

Find the Monash Bridges / Figshare DOIs and download the raw EEG and metadata for Tononi first. Report the exact files: EEG (EDF or BrainVision), the event/awakening file, and the additional data file with report labels and ratings. If the data is not downloadable without login, report the URL and status and stop — do not invent paths.

Preprocessing (pre-specify all parameters before computing):
- Load EEG, resample to 500 Hz, band-pass 0.5–45 Hz, notch at line frequency.
- Exclude bad channels by a stated rule (flat, or variance > 10x median after conditioning). Report channels retained per subject. GATE: if fewer than 32 usable channels remain for more than 2 subjects, stop and report.
- For each awakening: take the 120 s pre-awakening window (ending 1.5 s before the awakening onset). Segment into non-overlapping 4 s windows. Report the number of sub-windows per awakening.
- Also compute a 30 s window immediately before the awakening as a secondary check.

BINDING PROXIES — individual, not a composite. Do not average them into one score.

Compute per 4 s sub-window, then average per awakening window:
1. participation_ratio (participation ratio of the delay-embedded covariance spectrum, m=10, tau=10 samples)
2. top5_variance (variance explained by top 5 PCs of the embedded state)
3. ar5_prediction_error (multivariate AR(5), residual variance / signal variance)
4. partition_irreducibility (odd/even channel split for now; also compute anatomical left/right if channel coordinates or labels allow — report which was used)
5. global_synchrony (mean absolute pairwise channel correlation — new, per the strategic assessment)
6. global_pc1_variance (variance explained by the first PC across all channels — global attractor proxy)

COMPLEXITY PROXIES — per 4 s sub-window, averaged per window:
1. Lempel–Ziv
2. permutation entropy n=5
3. spectral entropy 0.5–45 Hz
4. integrated-information proxy (state which)

INVARIANCE CHECKS — before looking at report labels

The previous run failed a construct-validity check because V1 and V2 of Cambridge gave opposite directions with different references. Verify the proxies are invariant:
- Recompute each binding proxy with common-average reference and with Cz reference. Report the correlation between the two versions across windows. If r < 0.7, the proxy is reference-dependent — report this explicitly and flag it.
- Recompute with 10 s windows and compare with 4 s. Report correlation.
- Recompute the partition irreducibility with odd/even vs left/right split. Report correlation.
If a proxy is not invariant to reference, montage, or window, do not use it as the primary. State which proxies passed the invariance check and use only those for the main test.

THE TEST — per awakening, per subject

1. Group awakenings by report category: Experience, No experience, Without recall. Report counts per subject.
2. For each proxy, compare across the three categories (within subject where possible, and pooled): mean, SD, standardised effect size (Experience vs No experience), paired t if within subject.
3. Prediction: binding proxies are PRESERVED in No experience (not significantly lower than Experience; or at least significantly higher than a genuinely unbound reference — the awake/eyes-open or induction window if present). Report the No experience vs Experience difference for each proxy.
4. Complexity: if complexity drops from Experience to No experience while binding does not, that is the dissociation. Report whether it occurs.
5. Graded: correlate each proxy with Perception and Thought ratings across awakenings, within subject and pooled. Prediction: binding is independent of the graded ratings; complexity or a folding proxy tracks them.
6. Confound check: compute an artefact/motion index (e.g. high-frequency power, channel variance) per window and compare across categories. If binding differences are explained by motion, report that as F5.
7. Out-of-subject validation: train a classifier on 30 subjects to distinguish Experience from No experience using binding vs complexity separately, and test on the remaining 9. Report held-out AUC for binding vs complexity. Prediction: binding AUC is low (it is preserved); complexity AUC is higher.

REPLICATION

If Tononi supports P1, run the same pipeline on Aamodt (Set 17 or 18) and Zhang & Wamsley (Set 1). Report whether P1 holds in both. If it holds in only one, report F6.

OUTPUT

- DREAM_REPORT.md: acquisition paths, preprocessing parameters, invariance check results, per-category results for every proxy, the dissociation result, the confound check, the out-of-subject validation, the replication, and a section "What would have counted against the hypothesis" listing F1–F6 and which occurred.
- dream_windows.csv: per awakening, per proxy values.
- dream_group.csv: per subject, per category contrasts.
- Figures: example pre-awakening timeseries; group binding vs complexity across the three categories; Perception/Thought correlation scatter.

Commit and push after each stage. If a dataset fails to download, report the exact URL and status and continue to the next. Do not stop unless Gate fails.

Do not tune parameters after seeing results. State every parameter before computing.      before running this lets first dicuss how you would do it because failure is not an option again
