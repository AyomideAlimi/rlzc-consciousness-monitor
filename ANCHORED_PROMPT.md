<current_datetime>2026-12-27T17:46:14.902+00:00</current_datetime>

Before doing anything else: create ANCHORED_PROMPT.md in the repository root containing the full text of this message, then commit and push with the message "Add LOC-anchored analysis instructions".

Read DS004541_PROMPT.md and TEST2_SHARP_REPORT.md first. Do not use global change-point detection (PELT) — the previous run's 708 s offset means the detector locked onto induction, not LOC. This task anchors directly on the loc and roc timestamps.

Use the EDFs already in data/ds004541/ (Git-ignored but present). If a subject's EDF is missing, report it and skip — do not re-download. If a download is genuinely needed, report the URL and status.

TASK — LOC/ROC-anchored comparison on ds004541.

1. For each subject with both loc and roc in the events file (sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, sub-10), record exact loc and roc onset times in seconds. Report sub-11 separately as unanchored.

2. Pre-specify two window widths: 30 s and 120 s. For each width define four windows per subject: pre-LOC = [loc − W, loc), post-LOC = [loc, loc + W), pre-ROC = [roc − W, roc), post-ROC = [roc, roc + W). Clip at recording boundaries and note actual duration.

3. Use the same preprocessing and proxies as run_ds004541_sharp.py: 50 Hz notch, 0.5 Hz high-pass, demean, usable channels per the quality gate, resample 500 Hz, 0.5–45 Hz band-pass, common average. Binding proxies: participation_ratio, top5_variance, ar5_prediction_error, binding_score, binding_composite. Complexity proxies: lempel_ziv, permutation_entropy, spectral_entropy, integrated_information_proxy. Segment each anchored window into non-overlapping 4 s sub-windows, compute each proxy per sub-window, average per window, report sub-window count.

4. Per subject and per window width, for each proxy:
   - LOC drop = mean(pre-LOC) − mean(post-LOC), in native units and standardised by pooled SD across that subject's windows.
   - ROC recovery = mean(post-ROC) − mean(pre-ROC), same standardisation.
   - Report sign and magnitude.

5. Group comparison across the 7 anchored subjects, per window width:
   - One-sample test on standardised LOC drop for each proxy (different from zero?): mean, SD, t, p, direction count.
   - Paired comparison: is the standardised binding LOC drop larger in magnitude than each complexity proxy's? Mean difference, dz, t, p.
   - Same for ROC recovery.
   - Prediction: binding drops at LOC (negative), recovers at ROC (positive), drop larger than any complexity proxy's, complexity changes more gradually. Report whether prediction holds.

6. Sharpness without change-point detection: fit a linear slope to each proxy across the 120 s pre-LOC window and across the 120 s post-LOC window; report |slope_post − slope_pre| standardised, binding vs complexity. Also report ratio of 30 s drop to 120 s drop — sharper collapse shows larger 30 s drop relative to 120 s.

7. Secondary check: each proxy in the first 120 s of the recording (baseline) compared with pre-LOC and post-LOC.

8. Output: TEST2_ANCHORED_REPORT.md with loc/roc table, every pre-specified parameter, per-subject results, group results for both widths, sharpness comparison, verdict on whether prediction holds, and "What would have counted against the hypothesis". CSVs: anchored_windows.csv, anchored_group.csv. Commit and push after each subject. Record per-subject errors and continue.

9. At the end, report in plain text: group binding LOC drop (mean, SD, p), group binding ROC recovery, and the paired comparison of binding vs each complexity proxy on the LOC drop.

Do not tune any parameter after seeing results. State every parameter before computing.


<tagged_files>
* /workspaces/rlzc-consciousness-monitor/README.md (16 lines)
</tagged_files>
