<system_reminder>
<environment_limitations>
Current command-sandbox guidance, superseding earlier sandbox status:
You are *not* operating in a sandboxed environment dedicated to this task. You may be sharing the environment with other users.

This session can show the user a secure prompt for passwords that commands ask for. When a command needs `sudo` and sudo asks for a password, run it with `sudo -A`: sudo then asks the user through that prompt, the answer goes only to sudo and is never shown to you, and the command does not hang. Use `sudo -A` rather than `sudo -n`, plain `sudo`, or `sudo -S`, and never ask the user for a password yourself.
</environment_limitations>
</system_reminder>

<current_datetime>2026-12-17T15:31:24.495+00:00</current_datetime>

Before doing anything else: create a file TEST2_PROMPT.md in the repository root containing the full text of this message, then commit it with the message "Add Test 2 instructions". This is so the instructions survive a Codespace restart.

Checkpoint rule: write results to files as you go, never hold more than a few minutes of work in memory. After every 3 candidate datasets evaluated, append findings to PHASE0_FINDINGS.md and commit. After every subject processed in later phases, append results to the relevant CSV and commit.

Prefer direct repository APIs over web search: OpenAlex API, Crossref API, Zenodo API, OpenNeuro GraphQL, PhysioNet content listing, DANDI API. Only use general web search as a fallback, and checkpoint its results immediately.

Approval rule: minimise tool approvals. Write the analysis as a single Python script, and launch it with a single shell command in the background. Two approvals total is the goal.

If this chat is interrupted, on restart I will send: "Read TEST2_PROMPT.md and PHASE0_FINDINGS.md and continue from the last completed checkpoint." Read those files, determine the last completed gate from the repository contents, and resume without redoing completed work.

---

THE HYPOTHESIS

In a system losing consciousness, a measure of constitutive binding — the system's global dynamics constrained to a single, indivisible, low-dimensional manifold, measured as attractor constraint and irreducibility under partition — collapses sharply at the moment responsiveness is lost, while a measure of complexity (Lempel–Ziv, permutation entropy, spectral entropy, integrated-information proxy) declines gradually. The rival theory predicts complexity declines smoothly with no sharp binding collapse. The test is whether binding and complexity behave differently at the transition, with binding switching off sharply and complexity fading.

PHASE 0 — Find the dataset (GATE 0)

Search OpenNeuro, PhysioNet, Zenodo, OSF, the Cambridge Data Repository, and any other public repository you can reach. Check these specifically, plus anything else you find:

- Cambridge propofol sedation dataset (Chennu et al. 2016) — 91-channel EEG, four sedation levels, auditory discrimination task.
- Any OpenNeuro dataset with propofol, sevoflurane, ketamine, or xenon sedation that has event files with responsiveness markers.
- Any PhysioNet dataset with anaesthesia EEG plus behavioural event labels.
- Any Zenodo, OSF, or DREAM-type dataset with sleep or anaesthesia transitions plus report or responsiveness timings.

The dataset must satisfy all three requirements:

1. Multichannel EEG — at least 32 channels, ideally 64 or more. Report the exact channel count and sampling rate from the dataset metadata, not from the abstract.
2. Behavioural responsiveness timings in the deposited data files — the exact moments responsiveness is lost and regained (LOR/ROR), or per-trial behavioural response times during a task, or per-awakening responsiveness/report labels. These must be stored as timestamps or event markers in the data files, not only summarised in a paper's tables. Report which file contains them and the exact column or event names.
3. Open access — downloadable now without an application, data-use agreement, or author request. A free account registration is acceptable only if the download itself needs nothing further. State the licence and access route.

For each candidate, report a table: dataset name, repository, DOI/URL, subjects, EEG channels, sampling rate, what behavioural labels exist, which file contains them, exact column or event names, access status, licence.

GATE 0: state which single dataset, if any, satisfies all three and will be used. If none does, report which requirement is missing from each of the closest candidates and stop. Do not propose weaker tests or workarounds.

PHASE 1 — Acquire and verify (GATE 1)

Download or clone the chosen dataset. Load one representative recording with MNE (or the appropriate loader for its format). Report: number of subjects, number of recordings, channel count, sampling rate, recording duration, file format, and whether the behavioural timings from Phase 0 are readable and aligned to the EEG samples. Report the exact paths of the behavioural files.

GATE 1: if the EEG loads, the channel count and sampling rate match the metadata, and the behavioural timings are readable and aligned, proceed. Otherwise report the failure and stop.

PHASE 2 — Extract behavioural anchors

Extract the responsiveness data from the deposited files. Depending on what Phase 0 found, this will be one of:

- LOR/ROR timings: for each subject, the timestamp of loss of responsiveness and the timestamp of return of responsiveness. Report the distribution of inter-response intervals and the rule used to define the transition (for example, a gap in responses exceeding a pre-specified threshold).
- Trial-level task responses: for each trial, the stimulus time, response time, and correctness. Define the behavioural threshold per subject or per sedation level.
- Per-awakening report labels: for each awakening, the timestamp and the report classification.

Produce behavioural_anchors.csv with one row per subject per transition or per trial, containing the exact timestamps. Report how many subjects and transitions are usable. If fewer than 5 subjects have usable transitions, stop and report.

All threshold and window definitions must be pre-specified before any EEG analysis and stated in the report.

PHASE 3 — Preprocessing

For each subject and each relevant recording:

1. Load with MNE, resample to 500 Hz (state the anti-aliasing filter).
2. Band-pass 0.5–45 Hz (state filter type and order).
3. Common average reference. Report flat or noisy channels excluded, per subject.
4. Segment into non-overlapping windows of 4 s. State W = 4 s and do not change it after seeing results.
5. If the dataset includes TMS runs, additionally state and apply a TMS-artefact procedure (interpolation of the ±20 ms window around each pulse, or ICA removal of muscle artefact), and report the number of pulses processed per subject.
6. Label each window relative to the behavioural anchor: pre (before the loss/transition), transition (within ±30 s of the anchor), post (after), baseline (awake or rested).

GATE 3: report the number of usable windows per state per subject. Exclude subjects with fewer than 10 usable windows in any state and list the exclusions.

PHASE 4 — Binding proxy

Compute per 4 s window (all parameters pre-specified; do not change after seeing data):

1. Delay-embed each channel with m = 10, τ = 10 samples at 500 Hz.
2. Global dimensionality: participation ratio of the embedded covariance spectrum. Lower = more constrained = higher binding.
3. Manifold constraint: fraction of variance explained by the top k = 5 principal components. Higher = stronger global constraint.
4. Global prediction error: multivariate linear AR model of order p = 5; residual variance divided by signal variance. Lower = higher binding.
5. Irreducibility under partition: split the channels into two halves by a pre-specified rule (state the rule — e.g. odd/even channel index). Compute the prediction error for each half separately and for the whole. binding_score = mean(half error) − whole error. Positive = the whole is more constrained than its parts = irreducible.

Per-window output: participation_ratio, var_explained_top5, global_pred_error, binding_score.

If TMS runs are present, also compute per pulse: evoked response (−200 ms to +800 ms), global field power peak, propagation ratio relative to pre-pulse baseline, spatial spread, and evoked irreducibility under the same channel partition.

PHASE 5 — Complexity proxy

On the same windows, compute: Lempel–Ziv complexity (binarised, state the threshold rule), permutation entropy (n = 5), spectral entropy (0.5–45 Hz), and one integrated-information proxy (state which — e.g. PyPhi Φ* if installable, otherwise geometric ΦG or a transfer-entropy-based approximation — and why).

Per-window output: lz, perm_entropy, spec_entropy, phi_proxy.

PHASE 6 — The sharp test

1. Align the binding and complexity timeseries to the behavioural anchors from Phase 2.
2. Predictive comparison: for each subject, fit logistic regression (state pre vs transition) using the binding proxy alone, each complexity proxy alone, and both. Report AUC per subject and pooled. Prediction: binding AUC > complexity AUC.
3. Change-point comparison: detect the sharpest change point in each proxy timeseries (PELT or Bayesian change-point). Report the offset between each detected change point and the behavioural anchor, and the magnitude of the change. Prediction: the binding change point is closer to the anchor and the change is larger/sharper than for complexity.
4. Sharpness comparison: compare the standardised drop in each proxy between pre and post states. Report standardised effect sizes for binding proxies and complexity proxies side by side. Prediction: binding effect size > complexity effect size, and binding transition is sharper.
5. Dissociation count: for each subject, report whether binding and complexity diverge in the predicted direction. Count how many subjects show the predicted pattern.
6. Correlation check: report the correlation between binding and complexity proxies across all windows. If r > 0.8, report explicitly that binding may be reducible to complexity and that this counts against the framework.

If the dataset has multiple sedation levels or repeated awakenings, run the comparison across the ordered gradient and report whether the dissociation tracks depth.

PHASE 7 — Final report

Produce:

1. TEST2_REPORT.md — Phase 0 dataset table and Gate 0 decision; Phase 1 verification; every pre-specified parameter; Phase 6 results with effect sizes and directions; the correlation check; a final verdict stating whether the hypothesis was supported, not supported, or undetermined.
2. behavioural_anchors.csv
3. test2_windows.csv — per-window proxy values.
4. Figures: (a) example subject binding and complexity traces aligned to the anchor; (b) group-level effect size comparison (binding vs complexity); (c) change-point offset scatter; (d) binding–complexity correlation scatter; (e) if TMS is present, evoked response awake vs sedated.
5. A section titled "What would have counted against the hypothesis" — state explicitly which result would have falsified the dissociation and whether it occurred.

Reporting rules: report every gate outcome including failures. If any parameter was adjusted after seeing data, state it and why. If the prediction fails, report it as a failure. Do not reinterpret a null result as support.

Begin at Phase 0. Report Gate 0 and, if it passes, continue through Phase 7 without pausing.
