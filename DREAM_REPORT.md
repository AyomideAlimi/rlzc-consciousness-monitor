# DREAM binding–folding analysis: acquisition gate

## Status

**Tononi stopped before EEG analysis.** The Tononi metadata are publicly downloadable, but raw EEG could not be retrieved from the public download endpoints tested in this environment. No Tononi preprocessing, proxy computation, category comparison, classifier, figures, or replication was run.

The analysis did not pass the raw-data availability gate. In particular, do not interpret this report as evidence for or against the binding–folding predictions.

## Acquisition record

The Monash Bridges record is [Tononi Serial Awakenings](https://bridges.monash.edu/articles/dataset/Tononi_Serial_Awakenings/23306054), DOI `10.26180/23306054.v4`, Set 13, Amendment 3, licensed CC BY 4.0. Its Figshare API metadata reported 287 samples, 39 subjects, all samples N2, and no wake samples. The dataset description identifies:

- `Data/Records.csv` — awakening metadata and experience-category codes.
- `Data/AdditionalData.csv` — Perception, Thought, and subjective-duration ratings.
- `Data/HydroCelGSN256v10.sfp` — electrode coordinates.
- 287 EDFs, named `sXX_epXX.edf`.

The API reported one ZIP, 3,741,061,543 bytes:

- Archive URL: `https://ndownloader.figshare.com/files/71628679`
- API file URL: `https://api.figshare.com/v2/file/download/71628679`

### Transfer attempts

| Resource / URL | Request | Result |
|---|---|---|
| `https://ndownloader.figshare.com/files/71628679` | GET, one attempt, 15 s connect timeout | curl exit 28; timed out connecting to `au-east.erc.monash.edu.au:443` after 15 s |
| `https://api.figshare.com/v2/file/download/71628679` | GET, one attempt | HTTP 403 Forbidden |
| `https://figshare.com/ndownloader/articles/23306054/versions/4` | GET with byte range | HTTP 202, zero bytes; no archive returned |
| `https://bridges.monash.edu/ndownloader/articles/23306054/versions/4` | GET with byte range | HTTP 202, zero bytes; no archive returned |

The alternate Figshare article `https://figshare.com/articles/dataset/Serial_awakenings_Tononi_lab_hdEEG/18282836`, DOI `10.6084/m9.figshare.18282836.v5`, lists the EDFs individually, but its license metadata is null. The first EDF listed is `s01_ep01.edf` (30,906,048 bytes):

- `https://ndownloader.figshare.com/files/71422696` — GET returned HTTP 403 Forbidden.
- `https://api.figshare.com/v2/file/download/71422696` — GET returned HTTP 403 Forbidden.
- `https://ndownloader.figshare.com/files/71422696?download=1` — GET returned HTTP 403 Forbidden.
- `https://figshare.com/ndownloader/files/71422696` — HTTP 202, zero bytes.

The article metadata endpoints themselves returned HTTP 200. The small metadata files were retrieved without authentication:

- `Data/Records.csv` — `https://ndownloader.figshare.com/files/71422516`, HTTP 200, 18,208 bytes.
- `Data/AdditionalData.csv` — `https://ndownloader.figshare.com/files/71422507`, HTTP 200, 7,654 bytes.
- `Data/HydroCelGSN256v10.sfp` — `https://ndownloader.figshare.com/files/71422513`, listed in the public API; not needed to establish the raw-EEG transfer failure.

The two downloaded CSVs each contain 287 data rows and match on all 287 filenames. The metadata report 120 s duration, 500 Hz, and 257 EEG channels for every record. The original hdEEG record says channel 257 is the reference channel. The Monash description says all samples are N2 and 0% wake; therefore this deposit does not itself provide the awake/eyes-open or genuinely unbound reference required for the strongest form of F1.

The CSV header uses codes `NE:0, CEWR:1, CE:2`, while the Monash description decodes categories as `NE = No Experience`, `DEWR = Experience without recall`, and `DE = Experience`. Treat the `CE`/`CEWR` versus `DE`/`DEWR` acronym discrepancy as a metadata issue to resolve against the source documentation before any category analysis. There are 107 rows with code 0, 56 with code 1, and 124 with code 2. Perception and Thought are missing in 163 rows each.

**Blinding note:** while auditing the downloaded metadata, the coded category field and its counts were read before any invariance analysis. No EEG features or category-conditioned results were computed, and no feature choice was made from these counts. A future analysis must record this deviation and keep labels out of the pipeline/invariance code; it cannot claim the metadata audit was fully blind.

## Pre-specified analysis parameters (not executed)

These are the intended settings from the task, recorded here to distinguish the planned analysis from measurements that were actually performed:

- Resample to 500 Hz; estimate mains line frequency from EEG without using labels, apply a notch at that frequency, then 0.5–45 Hz band-pass.
- Apply one channel gate consistently across reference variants: remove flat channels and channels with conditioned variance greater than 10× the conditioned median; report counts by subject and stop if fewer than 32 channels remain for more than two subjects.
- For each record, verify the EDF time coverage and event/awakening alignment before extracting a window. Planned primary interval: 120 s ending 1.5 s before provoked awakening; secondary interval: 30 s with the same end buffer. Segment into non-overlapping 4 s windows; a complete 120 s interval contains 30 sub-windows, and a complete 30 s interval contains 7 (28 analyzed seconds). The CSV metadata alone does not establish whether the EDF timing supports the 1.5 s buffer.
- Compute binding proxies separately: delay-embedded participation ratio and top-five variance (m=10, tau=10 samples); normalized AR(5) residual variance; partition irreducibility using the stated parity split and, if coordinates validate it, anatomical left/right; mean absolute pairwise channel correlation; and global PC1 variance explained.
- Compute complexity proxies separately: Lempel–Ziv, permutation entropy (n=5), 0.5–45 Hz spectral entropy, and a named integrated-information proxy.
- Before category-based analysis, compare common-average versus Cz reference, matched 4 s versus 10 s windows, and parity versus anatomical partitions. Use only a predefined primary proxy for the primary test and report all measures and sensitivity results. No threshold or proxy-selection result was computed.
- Treat Experience, No experience, and Experience without recall as distinct categories. Use subject-aware inference; a non-significant difference is not evidence that binding is preserved. No valid awake/unbound comparison is present in the metadata.
- Falsifiers F1–F6 are **not evaluated**. In particular, F3 requires an awake comparison unavailable in the listed Tononi sample; F5’s motion interpretation also cannot be established from EEG variance alone.

## Alternative EEG access check (Kumral Set 19)

After Tononi's transfer failed, the public Kumral Set 19 record was checked as an alternative:

- Record: [FreiData, DOI 10.60493/31mg4-mfq53](https://freidata.uni-freiburg.de/records/31mg4-mfq53), CC BY 4.0.
- Archive: `https://freidata.uni-freiburg.de/api/records/31mg4-mfq53/files/Kumral%20et%20al.,%202023.zip/content`
- The archive is 46,588,397,863 bytes. A full archive download was not attempted. The endpoint supports HTTP byte ranges (HTTP 206), so selected files can be fetched from the archive without storing the full 46.6 GB ZIP.
- Successfully range-read and extracted one pilot EEG: `data/dream_kumral/Sub-004_task_sleep-awak004.edf` (70,945,024 bytes). MNE opened it successfully: 128 channels, 1000 Hz, 277 s.
- Also saved `Records.csv` (66 awakenings, 19 subjects), `Reports.csv` (42 text reports), and `Records-README.txt` under `data/dream_kumral/`. These are local-only ignored data files, not committed to Git.
- Records categories are 0 = no experience, 1 = experience without recall, 2 = experience; counts are 24, 0, and 42, respectively. Twelve subjects have both no-experience and experience cases. The reports metadata is not complete for all 66 records.
- The dataset page says sleep segments were extracted up to immediately before awakening, with as much as one minute potentially cut due to 30-second sleep-scoring resolution. Exact awakening onset and the requested fixed 120-second ending 1.5 s before onset are not established in the current record metadata.

The Aamodt evening and morning, and both Zhang–Wamsley Figshare records list EEG ZIP/EDF payloads, but a one-time range request to each largest payload returned HTTP 403. The public metadata records were accessible; EEG payload transfer was not verified there. Kumral is therefore the only additional DREAM subset with a confirmed EEG file accessible to this Codespace so far. The previously tested Tononi routes remain blocked as documented above.

## Kumral processing status

The processing implementation is in `scripts/run_dream_kumral.py` (commit `0effd3c`). It was compiled and exercised on the locally stored `Sub-004_task_sleep-awak004.edf` pilot. The quality gate retained 125/128 channels, and the proxy pipeline produced 104 metric-window rows across references, window lengths, and widths. This validates execution on that file only; it is not a group result.

The archive batch was started and is resumable. It completed two records before the execution environment terminated the long-running process (exit status 143):

| Record | Report category | Result |
|---|---|---|
| `Sub-001_task_sleep-awak003.edf` | Experience | 124/128 channels retained; 1,248 per-subwindow proxy rows saved |
| `Sub-002_task_sleep-awak001.edf` | No experience | 128/128 channels retained; 1,248 per-subwindow proxy rows saved |

The saved `dream_windows.csv` is therefore only a partial checkpoint. These two records belong to different subjects; they do not form a within-subject contrast. `dream_group.csv`, a complete report of proxy outcomes, and figures have not been produced. No conclusion about P1–P6 is supported by this partial run. The archive's byte-range endpoint returned HTTP 206 during the batch, so the immediate blocker was not an HTTP download failure.

The program now resumes from completed-record rows in `dream_windows.csv` and skips those records. Resume it with:

```sh
PYTHONPATH=scripts python scripts/run_dream_kumral.py
```

The full analysis remains outstanding. The metadata contain 12 subjects with both report categories (not the 30/9 split requested for the classifier); the exact 1.5 s awakening buffer remains unverifiable as described above. Label metadata were read before feature computation, so the run is not fully blinded.

Tononi remains unprocessed because its EEG download attempts failed as documented above. No binding–folding hypothesis verdict should be drawn from the acquisition check or the two-record checkpoint.
