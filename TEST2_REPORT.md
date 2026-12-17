# Test 2 report

## Phase 0 — Dataset search

The repository-by-repository discovery log and candidate comparison are in [PHASE0_FINDINGS.md](./PHASE0_FINDINGS.md). The closest requested dataset is the Cambridge Chennu propofol dataset (20 participants, 91 EEG channels, 4 recordings per participant, CC BY 2.0 UK). Its deposited `datainfo.mat` is described as containing per-condition average reaction times and correct-response counts; no per-trial response timestamps or LOR/ROR event markers are documented. The Cambridge landing-page metadata reviewed does not state its sampling rate.

The other closest candidates fail independently: DOSE-I has only 2 EEG channels (125 Hz), and the Oxford bench propofol dataset's Zenodo record is restricted and has no downloadable files. OpenNeuro's catalog request returned 100 records without keyword filtering; the PhysioNet catalog request failed (HTTP 404/502). These limitations are recorded rather than treated as proof of repository-wide absence.

## Gate 0

**FAIL — no dataset was verified to satisfy all three requirements.** In particular, the closest explicitly named candidate lacks deposited time-resolved behavioral anchors. Per the protocol, stop here; do not acquire a dataset or run Phases 1–7.

## Later phases

Not run because Gate 0 failed. No behavioral anchors, EEG windows, proxy values, statistical tests, or figures were produced. The hypothesis is **undetermined**; the failed data-availability gate is not evidence for or against the hypothesis.
## Stage 1 - searches and event inspection

Time: 2026-12-17 15:55:20 UTC

Completed OpenNeuro and PhysioNet searches. OpenNeuro inspected 0 datasets; PhysioNet inspected 0 projects. Details: behavioural_anchors.csv.

## Stage 2 - Gate 0

Time: 2026-12-17 15:55:21 UTC

Trial-level candidates: none

Graded candidates: none

Gate rule applied: >=32 EEG channels, open immediate access, plus trial timings or 3+ ordered behavioural levels.

## Stage 3 - analysis

Time: 2026-12-17 15:55:21 UTC

## TEST2 phase selection

No trial-level dataset passed Gate 0.

No graded dataset passed/was identified.



Figures:


## Stage 4 - finalization

# TEST2 Report

## Final Status

- Missing Phase 0 searches completed.
- Gate 0 applied against every inspected candidate.
- Per-subject errors are isolated and recorded under artifacts_test2/analysis_notes.json.

## Outputs

- behavioural_anchors.csv
- test2_windows.csv
- PHASE0_FINDINGS.md
- TEST2_REPORT.md
- figures in artifacts_test2/

## Gate 0 Decision

Trial-level: none
Graded: none
## Stage 4 - finalization

Time: 2026-12-17 15:55:21 UTC

Final outputs and committed checkpoints complete.

