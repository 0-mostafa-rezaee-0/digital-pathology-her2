# scripts

Run in this order to repeat the study. Install with `pip install -e ".[research]"`.

| Step | Command | Time |
|---|---|---|
| 1. Get ADEL fields | `python scripts/fetch_adel_fields.py fields` | 15 min, about 50 GB of traffic |
| 2. Get ADEL labels | `labels.csv` in `her2_dataset.zip`, see [data](../data) | |
| 3. Get HER2-IHC-40x | unzip its `train` and `test` folders side by side, see [data](../data) | |
| 4. Measure cells | `python scripts/measure_fields.py adel fields labels.csv cells_adel.npz` | 4 min |
| | `python scripts/measure_fields.py ihc40 ihc40_folder cells_ihc40.npz` | 2 min |
| 5. Choose settings | `python scripts/tune.py cells_adel.npz cells_ihc40.npz` | 15 s |
| 6. Test them | `python scripts/evaluate.py cells_adel.npz cells_ihc40.npz` | 10 s |
| 7. Page data | `python scripts/build_web.py cells_adel.npz fields` | 5 s |
| 8. Report | `python scripts/report.py` | 3 s |

Times are from a machine with 4 cores. `_common.py` holds the case split, the fast scorer and the
agreement measures. The split uses a fixed seed and was made before tuning.
