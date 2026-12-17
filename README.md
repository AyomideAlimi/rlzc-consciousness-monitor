# rlzc-consciousness-monitor
EEG-based consciousness transition detection using relative Lempel-Ziv complexity. Validated on Sleep-EDF polysomnography data.

## ds005620 practical load gate

Retrieve the OpenNeuro dataset (for example with `git-annex` and its `s3-PUBLIC`
remote), install MNE, and validate a sedation recording:

```bash
python -m pip install mne
python scripts/validate_ds005620.py /path/to/ds005620
```

The default check loads `sub-1036` run 1 and verifies 64 channels, 5 kHz sampling,
and the `Response/R128` onset/sample timings from the BIDS events TSV.
