# Reports

Each file is the plain-text report that a notebook wrote when it was run; `<FOODSEG_DATA>` stands for the data folder.
The main README lists the notebooks without a report and the notebooks behind each table of the article.

Words in the reports and their counterparts in the article:

| Reports | Article |
|---|---|
| NWAE (for example `NWAE_k5`) | EWAE (five-band EWAE for k = 5) |
| triage | budget-limited review |
| leaderboard mIoU | dataset-level mIoU |
| physical, weighed | target W |
| segmentation-attributable | target S (change caused by segmentation) |
| composition | dish per-gram table |
| calibrated | the estimator's per-pixel table q_c (not the post hoc recalibration of Section IV-C) |
| hidden energy | unmasked energy |
| estimator's own change | task-based change |
| `P1 PASS`, `C2 FAIL` and similar | criterion met or not met (register in Supplementary Section S9) |

A block that fails does not stop a notebook: its STATUS line reads `ERROR` with the reason, and the other blocks continue.
