<current_datetime>2026-12-25T07:05:35.188+00:00</current_datetime>

Before doing anything else: create a file ANCHORED_PROMPT.md in the repository root containing the full text of this message, then commit and push it with the message "Add LOC-anchored analysis instructions".

Read DS004541_PROMPT.md and TEST2_SHARP_REPORT.md first. Do not use global change-point detection (PELT) for this task — the previous run's 708 s offset means the detector locked onto induction, not LOC. This task tests the prediction directly by anchoring on the loc and roc timestamps.

Use the EDFs already downloaded in data/ds004541/ (they are Git-ignored but present). If a subject's EDF is missing, report it and skip that subject — do not re-download.

TASK — LOC/ROC-anchored comparison on ds004541.

1. For each subject with both loc and roc in the events file (sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, sub-10), record the exact loc and roc onset times in seconds.

2. Pre-specify two window widths: 30 s and 120 s. For each width, define four windows per subject: pre-LOC = [loc − W, loc), post-LOC = [loc, loc + W), pre-ROC = [roc − W, roc), post-ROC = [roc, roc + W). If a window runs past the recording start or end, clip it and note the actual duration.

3. Use the same preprocessing and proxies as run_ds004541_sharp.py (50 Hz notch, 0.5 Hz high-pass, demean, usable channels per the quality gate, 500 Hz, 0.5–45 Hz band-pass, common average; binding proxies: participation_ratio, top5_variance, ar5_prediction_error, binding_score, binding_composite; complexity proxies: lempel_ziv, permutation_entropy, spectral_entropy, integrated_information_proxy). For each anchored window, segment into non-overlapping 4 s sub-windows, compute each proxy per sub-window, and average per window. Also report the number of sub-windows.

4. Per subject and per window width, compute for each proxy:
   - LOC drop = mean(pre-LOC) − mean(post-LOC), in native units and standardised by the pooled SD across all windows for that subject.
   - ROC recovery = mean(post-ROC) − mean(pre-ROC), same standardisation.
   - Report direction (sign).

5. Group comparison across the 7 subjects, per window width:
   - One-sample test on the standardised LOC drop for each proxy (is it different from zero?), reporting mean, SD, t, p, and direction count.
   - Paired comparison: is the standardised binding LOC drop larger in magnitude than each complexity proxy's standardised LOC drop? Report mean difference, dz, t, p.
   - Same for ROC recovery.
   - Prediction: binding drops at LOC (negative drop) and recovers at ROC (positive), the drop is larger than any complexity proxy's, and complexity changes more gradually. Report whether the prediction holds.

6. Sharpness comparison that does not depend on change-point detection: for each subject fit a linear slope to each proxy across the 120 s pre-LOC window and across the 120 s post-LOC window, and report |slope_post − slope_pre| standardised, comparing binding vs complexity. Also report the ratio of the 30 s drop to the 120 s drop — a sharper collapse shows a larger 30 s drop relative to 120 s.

7. Also report, as a secondary check, the value of each proxy in the first 120 s of the recording (baseline/induction-free) and compare it with pre-LOC and post-LOC.

8. Output: TEST2_ANCHORED_REPORT.md with the loc/roc table, every pre-specified parameter, per-subject results, group results for both window widths, the sharpness comparison, a clear verdict on whether the prediction holds, and a section "What would have counted against the hypothesis". CSVs: anchored_windows.csv (per subject, window, proxy), anchored_group.csv. Commit and push after each subject. If a subject fails, record the error and continue.

9. At the end, report in plain text: the group binding LOC drop (mean, SD, p), the group binding ROC recovery, and the paired comparison of binding vs each complexity proxy on the LOC drop.


<tagged_files>
* /workspaces/rlzc-consciousness-monitor/README.md (16 lines)
</tagged_files>
