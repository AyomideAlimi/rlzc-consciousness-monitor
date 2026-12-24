<system_reminder>
<environment_limitations>
Current command-sandbox guidance, superseding earlier sandbox status:
You are *not* operating in a sandboxed environment dedicated to this task. You may be sharing the environment with other users.

This session can show the user a secure prompt for passwords that commands ask for. When a command needs `sudo` and sudo asks for a password, run it with `sudo -A`: sudo then asks the user through that prompt, the answer goes only to sudo and is never shown to you, and the command does not hang. Use `sudo -A` rather than `sudo -n`, plain `sudo`, or `sudo -S`, and never ask the user for a password yourself.
</environment_limitations>
</system_reminder>

<current_datetime>2026-12-24T19:58:04.986+00:00</current_datetime>

Before doing anything else: create a file DS004541_PROMPT.md in the repository root containing the full text of this message, then commit and push it with the message "Add ds004541 sharp test instructions". This is so the instructions survive a Codespace restart or deletion.

After each stage, commit and push. Do not hold more than a few minutes of work in memory without writing it to a file. If a dataset download fails or is slow, report the HTTP status and continue with what is available.

TASK — sharp-transition test on OpenNeuro ds004541.

1. Acquisition and verification. Clone or download ds004541 (8 subjects: sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, sub-10, sub-11; ses-01 and ses-02; CC0; 58 EEG channels at 1000 Hz; EDF format). Report the exact file paths. Start with sub-02 only to verify the pipeline before downloading all subjects.

2. Events. For every subject and session, read *_events.tsv. Report the complete set of unique trial_type values and, for each subject, the exact onset and sample of the rows labelled loc and roc (case-insensitive). Report which subjects have both, and the time between loc and roc. Also report baseline, start, end, and any verbal/motor/tetanic events.

3. Channel quality gate. For sub-02, load one EDF with MNE. Report raw signal offset and variance per channel before any filtering. Then apply DC-safe conditioning in this order: (a) notch filter at 50/60 Hz (state which line frequency the data uses), (b) high-pass filter at 0.5 Hz, (c) demean. Only after that, compute channel variance and identify unusable channels by a stated rule (flat, or variance more than 10x median). Report usable channel count under this rule and compare with the channels.tsv bad flags. GATE: if fewer than 32 usable channels remain, stop and report exactly what the conditioning produced. Otherwise proceed to all subjects.

4. Preprocess. Resample to 500 Hz. Band-pass 0.5-45 Hz. Common average reference over usable channels. Segment into non-overlapping 4 s windows across the recording. Label each window by position relative to loc: pre (before loc), transition (within ±30 s of loc or roc), post (after roc), baseline (first 2 minutes).

5. Binding proxy per window: delay-embed m=10, tau=10 samples; participation ratio; variance explained by top 5 PCs; AR(5) prediction error; partition irreducibility using a left/right hemisphere split on the usable channels (state the split). Complexity proxies: Lempel-Ziv, permutation entropy n=5, spectral entropy 0.5-45 Hz, one integrated-information proxy.

6. Sharp test per subject. Detect the sharpest change point in the binding timeseries and in each complexity timeseries using PELT or a Bayesian change-point method. Report (a) the offset between each detected change point and the loc timestamp, (b) the magnitude of the change in standardised units, (c) the slope before and after. Prediction: the binding change point is closer to loc than the complexity change points, and the binding drop is larger and sharper.

7. Group summary. Pooled results across the subjects with loc/roc: mean offset, mean standardised drop, direction counts for each proxy. Paired comparison of binding versus each complexity proxy on drop magnitude and offset. Report effect sizes and a simple significance test.

8. Output. TEST2_SHARP_REPORT.md with the events table, channel-quality gate result, every pre-specified parameter, per-subject and group results, and a "what would have counted against the hypothesis" section. CSV files for per-window proxies and per-subject change-point results. Commit and push after each subject.

If the download itself fails (no network, timeout, HTTP error), report the exact error for each URL tried and stop. Do not retry indefinitely.


<tagged_files>
* /workspaces/rlzc-consciousness-monitor/README.md (16 lines)
</tagged_files>
