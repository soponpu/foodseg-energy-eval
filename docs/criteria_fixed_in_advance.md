# Criteria recorded before each run

Each criterion below was written into its notebook before that notebook was run. For most experiments this was before
any result on that dataset; the criteria of notebook 49 (FoodSeg103 models on weighed dishes) were written after the
results of notebooks 30 and 37 on the same dishes were known, as its section states; those of notebook 57 after
the results of notebooks 30, 49 and 53; and those of notebooks 66 and 68 after the post hoc analyses of the same dishes
(status "after", semi-confirmatory in the article). The criteria of notebooks 18 to 22 carry no recorded date, and the five-band setting they test was chosen on the same FoodSeg103 test images (in-sample; Supplementary Section S9); the record of notebook 57 gives the month only. The criteria were not lodged with an external registry.

**Terminology map to the article.** The code calls the measure NWAE (`NWAE_k5`); the article calls it EWAE (five-band
EWAE for k = 5). In the sections of notebooks 30 and 37, "physical target T" is the article's weighed target W; the
article's T is the tabulated target. The criteria below keep the wording in which they were recorded: the
"composition table" (densities ρ_c) is the article's dish per-gram table, the "calibrated per-pixel table" is its
per-pixel table, and model "families" are its model sets. Status "pre", "after" and "post hoc" are the article's confirmatory, semi-confirmatory and exploratory.

Before each of the experiments below was run, its notebook stated a gate that must reproduce values already
obtained and the criteria by which its outcome is labeled. The report written by the notebook prints the label
together with the numbers behind it. This file collects those criteria and the recorded outcomes. Notebook numbers
are those of this repository. Table and section numbers of the article quoted in a section may differ from those of
the published article; the register of Supplementary Section S9 gives the correspondence.

## Notebook 18: Released models: inference and per-image analysis

**Pass criteria (fixed before the results were seen)**

| Result | Condition |
|---|---|
| `[GATE FAIL]` | any gate value differs from the paper by more than 0.001 |
| `[REPLICATES]` | the per-image inversion of the five-band map is below that of mIoU with disjoint 95% bootstrap intervals |
| `[SELECTION CHANGES]` | over all model subsets, the five-band map selects the best model at least 5 points more often than mIoU with a bootstrap interval excluding 0, **or** mIoU's top model is wrong (ties < 1% excluded) |
| `[SELECTION UNCHANGED]` | the interval of the difference includes 0 and mIoU's top model is correct |
| `[MIXED]` | otherwise |

A dataset-level pairwise comparison is also reported and labeled **post hoc**: it was added after the results were seen.

## Notebook 19: Released models: budget-limited triage

**Pass criteria (fixed before the results were seen; evaluation crop is primary)**

| Result | Condition |
|---|---|
| `[GATE FAIL]` | any gate value differs from the paper by more than 0.05 points, or a Spearman value by more than 0.01 |
| `[TRIAGE REPLICATES]` | coverage@10% difference (five-band map − mIoU) has a 95% interval above 0 **and** the five-band map wins on at least 9 of 11 models |
| `[TRIAGE PARTIAL]` | the interval is above 0 but the map wins on fewer than 9 models |
| `[TRIAGE DOES NOT REPLICATE]` | the interval includes or lies below 0 |

## Notebook 20: Independence of the target and robustness on real predictions

| # | Test | Question |
|---|---|---|
| 1 | **Cross-source matrix**: measure and target from different tables (ours / Nutrition5k) on the classes whose names match exactly | Does the advantage hold when the target is not computed from the measure's table? |
| 2 | **Thickness**: target multiplied by a lognormal factor per class and image, σ = 0.3 / 0.6 / 1.0 | Does the conclusion hold on real predictions when area is not proportional to mass? |
| 3 | **Unverified dense classes**: walnut, almond, peanut, cashew, chocolate scaled ×0.5–×1.5 in the target | Does the conclusion depend on densities that were not checked? |
| 4 | **Shuffled densities**: class-to-band assignment permuted 50 times | Does the advantage come from knowing which classes are dense? |

**Pass criteria (fixed before the results were seen; released models are primary)**

| Result | Condition |
|---|---|
| `[GATE FAIL]` | cached values differ from the paper by more than 0.001 (inversion) / 0.05 (coverage), or the exact-match set is not 34 ± 3 classes, or the rank correlation of the two tables on it differs from 0.976 by more than 0.02 |
| `[INDEPENDENT: REPLICATES]` | in both off-diagonal cells the five-band inversion interval lies below that of mIoU **and** the coverage@10 difference interval lies above 0 |
| `[INDEPENDENT: PARTIAL]` | one cell only, or inversion only, or coverage only |
| `[INDEPENDENT: FAILS]` | neither cell |
| `[THICKNESS: HOLDS]` | at σ = 0.6 the five-band map has lower inversion and higher coverage@10 than mIoU in every draw |
| `[DENSE: HOLDS]` | under every perturbation of the dense classes, the five-band map has lower inversion and higher coverage@10 than mIoU |
| `[SHUFFLE: CONFIRMS]` | 95% of shuffled inversion rates lie above that of the true assignment |

Note that both tables draw on standard food-composition references: test 1 shows that the result does not depend on
one transcription of the table, not that it survives an independent physical measurement.

## Notebook 21: Parameter sweep of the boundary-aware measures

**Pass criteria (fixed before the results were seen; our eight baselines are primary)**

| Result | Condition |
|---|---|
| `[GATE FAIL]` | the cache does not reproduce the paper's inversion of mIoU / fwIoU / five-band map within 0.001, **or** an anchor differs from mIoU by more than 0.002 |
| `[TUNING: CLOSES NO GAP]` | for every measure and both families, the best setting has higher inversion than fwIoU and lower coverage@10 than the five-band map |
| `[TUNING: BEATS fwIoU]` | some measure's best setting beats fwIoU but not the five-band map |
| `[TUNING: MATCHES NWAE]` | some measure's best setting matches or beats the five-band map |

## Notebook 22: Robustness checks

**Checks and pass criteria (fixed before the results were seen; released models are primary unless stated)**

| # | Check | Criterion |
|---|---|---|
| T1 | Bootstrap intervals of Boundary IoU / boundary F1 / wIoU at their conventional settings | reported (Supplementary Section S7.3) |
| T2 | **Relative energy error**: target = E / Σ\|G_c\| d_c; inversion and coverage@10, crop and full resolution | `[RELATIVE: HOLDS]` if five-band < fwIoU < mIoU in inversion and five-band > fwIoU > mIoU in coverage (crop) |
| T3 | Band representative = **band index** (1…k) instead of the median density, at k = 3, 5, 10; also the geometric mean of each band and the ranks of d | `[ORDINAL: SUFFICIENT]` if inversion ≤ 0.27 at k = 5; `PARTIAL` if below fwIoU; `FAILS` otherwise |
| T4 | Per-image mIoU averaged over **ground-truth classes only** | `[MIOU-DEF: NOT THE CAUSE]` if inversion ≥ 0.38 and coverage ≤ 24 |
| T5 | Dataset-level pairwise agreement over all pairs of released models; bootstrap of the CCNet R50 vs FPN R50 ReLeM pair | reported |
| T6 | Thickness as a **per-class bias fixed across images**, t_c ~ lognormal(0, σ), 50 draws at σ = 0.3 / 0.6; class pairs reordered and classes moved between bands | `[CLASS-BIAS: HOLDS]` if five-band < mIoU in 50/50 draws at σ = 0.3 |
| T7 | Beverages (wine, milkshake, coffee, juice, milk, tea) and *other ingredients* removed from target and measure | `[BEVERAGE: ROBUST]` if inversion changes by ≤ 0.01 and coverage by ≤ 1 point |
| T8 | Spearman(log mean region area, log density) over the 103 classes | reported |
| T9 | **Tie-aware inversion**: a tie in the measure with no tie in the target counts as half an error | `[TIES: NEGLIGIBLE]` if every measure changes by ≤ 0.01 |

Gate: the cache must reproduce the paper (inversion of mIoU 0.4233 / fwIoU 0.3474 / five-band 0.2420; coverage@10
20.24 / 31.68). T3 uses the Table S2 bands at k = 3 and 5.

## Notebooks 23–24: Second benchmark: MyFoodRepo

Fixed on 2026-10-14, before any model was trained on this dataset.

**Data and evaluation set.** MyFoodRepo version 2.0 [as recorded; the archives the notebooks download are release 2.1] (Kaggle copy `awsaf49/food-recognition-2022-dataset`; 39,962
training and 1,000 validation images, 498 classes, COCO format). The original plan named version 2.1 from AIcrowd;
its download server was unavailable, and the source was changed before training. The evaluation set is the 1,000
validation images plus 2,000 training images held out at random (seed 42), 3,000 in total, scored on a 512 × 512
centre crop after resizing the short side to 512.

**Training.** The eight baselines of notebooks 06/09 with the same recipe and the same number of training samples
as 30 FoodSeg103 epochs (149,490 samples, rounded up to 9,344 iterations of batch 16). Overlapping instances are
painted largest first. Change from notebooks 06/09: augmentation draws are made per sample and per epoch.

**Energy densities.** `data/myfoodrepo/mfr_energy_density_table.csv` (498 classes; SHA-256
`bcfec6becf0d5aed1424b0c6c8e246734455d3fa03bd851b8c7565fecb0e67c5`), assigned from the class names alone in kcal per
100 g as ordinarily served (cooked foods as cooked, drinks as drunk) from standard food-composition reference values,
before any model on this dataset had produced a prediction. 46 classes are flagged as drinks. Bands: classes sorted
by density, nominal quantile cuts, a cut never separating equal densities (ties go to the lower band); band sizes
254/244 (k = 2), 166/166/166 (k = 3), 101/102/97/99/99 (k = 5); representative = median density of the band.

| Result | Condition |
|---|---|
| `[GATE FAIL]` | the density table differs from the hash above, or fewer than 6 models complete, or the models span less than 5 points of dataset mIoU |
| `[REPLICATES]` | the signed five-band NWAE has lower per-image inversion than mIoU with disjoint 95% bootstrap intervals **and** its coverage@10 exceeds mIoU's with a 95% paired-bootstrap interval of the difference above 0 |
| `[PARTIAL]` | exactly one of the two |
| `[DOES NOT REPLICATE]` | neither |

Reported, not pass/fail: NWAE at k = 2 and 3, unsigned NWAE, fwIoU, AbsAreaErr and the other mask-only measures;
the cancellation ratio; the share of boundary pixels between two food classes; the analysis with drinks removed
from target and measures; the validation and held-out images separately.



## Notebook 30: physically measured target on Nutrition5k (Hand et al., 2026 annotations)

Fixed on 2026-10-18, before any network was trained on these images.

**Data.** Nutrition5k overhead RGB images (`imagery/realsense_overhead/<dish>/rgb.png`) and the 1,056-dish
ingredient-level masks of Hand et al. (repository `liamhand/ingredient-level-nutrition-regression`, CC BY 4.0;
40 categories). Five-fold cross-validation over dishes (seed 42); eight networks from `segmentation_models_pytorch`
(Unet-ResNet18, Unet-ResNet50, FPN-ResNet34, DeepLabV3+-ResNet50, PSPNet-ResNet34, Linknet-ResNet34,
FPN-MobileNetV2, DeepLabV3+-EfficientNet-B3), ImageNet encoders, 30 epochs, batch 8, AdamW 2e-4, flip test-time
augmentation. Dishes with any mask lacking nutrition are kept for training the networks but excluded from evaluation and from the rate tables q_c and ρ_c.

**Estimator and target.** q_c = median kcal per pixel of category c over the training dishes of the fold (perfect
masks). Ê(P) = Σ_c |P_c| q_c; physical target T = |Ê(P) − E_weighed|, E_weighed = sum of the weighed energies of the
annotated ingredients (an ingredient repeated across masks counted once).

**Measure under test.** Signed five-band measure, quantile cuts and band medians (Definition 2 and Eq. (3) of the article; Section III-C), built from the
composition densities ρ_c = pooled kcal per gram of the category over the training dishes of the fold.

| Result | Condition |
|---|---|
| `P1 PASS` | per-image inversion against T lower than fwIoU's, 95% paired image-bootstrap interval (1,000 resamples) of the difference excluding 0 |
| `P1 INCONCLUSIVE` | difference in favour, interval includes 0 |
| `P1 FAIL` | otherwise |
| `P2` | the same for coverage at a 10% budget |

Reported whatever the outcome: the same comparisons against mIoU and GT-only mIoU; the five-band measure built from
q_c; the unbanded tables; the table-based target |Σ_c (|P_c| − |G_c|) q_c|.

**Outcome (run 2026-10-18, A100; report not retained).** 970 dishes with complete nutrition,
27,146 comparisons in this first run (run 1 in the article; 27,150 in the second run, run 2, whose cache the article uses; the verdicts are the same); median error of the estimator with perfect masks 18.7%. Five-band measure (composition ρ):
inversion 0.414 against fwIoU 0.442, paired difference +0.028 [0.014, 0.043] → `P1 PASS`; coverage at 10% 22.0
against 22.7, difference −0.71 [−2.93, 1.54] → `P2 FAIL`. Against mIoU: +0.036 [0.019, 0.054] in inversion and
+4.96 [2.78, 7.13] in coverage.

**Second run (2026-10-18, A100; the first run's report and cache were not retained).** Same
verdicts: inversion 0.413 against fwIoU 0.443, +0.030 [0.015, 0.044] → `P1 PASS`; coverage 22.2 against 22.7,
−0.48 [−2.72, 1.80] → `P2 FAIL`. The article analyzes this run (run 2); the criterion was judged on run 1. Its `hand_counts.npz` is in `weighed_counts.zip`, and its report is `reports/report_30_n5k_weighed_dishes_A100.txt` (generated 2026-10-18T23:03:06); the report of run 1 was not retained.
Post hoc, not part of the criteria: leaving out any one network keeps the inversion gain at 0.029–0.031 (all
intervals above 0) and the coverage difference at −1.48 to −0.16 (all intervals contain 0).

**Post hoc sensitivity (notebook 31, not part of the criteria).** Nutrition5k also records a total energy
per dish (`dish_nutrition.csv`) that includes ingredients without a mask; it exceeds the annotated sum by more than 5%
on 43% of dishes. Against that total the inversion difference is +0.001 [−0.014, 0.015] and the coverage difference
−2.4 [−4.9, 0.1]; on the 550 dishes whose masks account for the total within 5%, +0.023 [0.004, 0.043] and +3.4
[0.9, 6.4]. The criterion above names the annotated sum, and the article reports both.

## Notebook 32: current strong segmenters on FoodSeg103, and triage without labels

Fixed on 2026-10-19, before any of these networks was trained.

**Models.** SegFormer-B5 (from `nvidia/segformer-b5-finetuned-ade-640-640`) and Mask2Former Swin-B (from
`facebook/mask2former-swin-base-ade-semantic`), fine-tuned on the FoodSeg103 training split for 20,000 iterations,
batch 8, AdamW, linear warm-up and polynomial decay, the scale-and-flip 512 crop of notebook 06; evaluated on the
512 centre crop of notebooks 06 and 24.

| Result | Condition |
|---|---|
| `GATE` | ground-truth crop counts identical to `old8_crop.npz`; each new model within 30–60 dataset mIoU |
| `S1 PASS` | over per-image comparisons involving at least one new model (new models with the eleven released ones and with each other), five-band EWAE inverts less than fwIoU against the table-based target, 95% paired image-bootstrap interval of the difference excluding 0 (`INCONCLUSIVE` if in favour but the interval includes 0, otherwise `FAIL`) |
| `S2 PASS` | for every new model, coverage at 10% of five-band EWAE exceeds mIoU's, paired interval above 0 |
| `L1 PASS` | for every new model, coverage at 10% of the label-free signed error \|Σ_c (\|P_c\| − S_c) d⁽⁵⁾_c\| (S_c: soft area, the sum of softmax probabilities of class c) exceeds that of mean pixel entropy, paired interval above 0 |

Reported whatever the outcome: inversion of every measure on the combined family, leaderboard mIoU, coverage of mean
entropy, 1 − mean maximum probability, the label-free measure with the full table, and the label-based measures.

**Outcome (training and inference run 2026-10-19, A100 80 GB, report `report_32_strong_models_A100.txt`; its analysis cell stopped because the original table file was missing, and the values below, with the original table, were computed from the cached counts and are reproduced in `report_45_foodseg103_results_from_cache_CPU_original_table.txt`).** Gate met: ground-truth crop
counts identical to the cache; SegFormer-B5 40.70 and Mask2Former Swin-B 41.89 dataset mIoU. Over the 49,105
comparisons involving them, five-band EWAE inverts 0.229 against fwIoU 0.329, difference +0.099 [0.088, 0.111] →
`S1 PASS`. Coverage at 10% over mIoU: [+7.97, +14.64] and [+6.57, +12.88] → `S2 PASS`. Label-free signed energy
ranking minus mean entropy: [−4.91, +1.68] (SegFormer-B5) and [−0.30, +5.32] (Mask2Former) → `L1 FAIL`.

## Notebook 34: a FoodSeg103 network at published accuracy

Fixed on 2026-10-20, before training. Mask2Former Swin-L (from `facebook/mask2former-swin-large-ade-semantic`),
40,000 iterations of 8 at a 768 crop (random scale 0.5–2 of a 768 short side), AdamW 1e-4 (backbone ×0.1), weight decay
0.05; inference at a 768 short side, scales 0.75/1.0/1.25, horizontal flip, 768 sliding window with stride 512;
probabilities resampled to the 512 evaluation crop of every other family.

| Result | Condition |
|---|---|
| `GATE` | ground-truth crop counts identical to `old8_crop.npz`; `HIGH ACCURACY` if dataset mIoU on the crop exceeds 47 (reported, not gated) |
| `H1 PASS` | over comparisons of the new network with each released network (and those of notebook 32 when present), five-band EWAE inverts less than fwIoU against the table-based target, 95% paired image-bootstrap interval of the difference excluding 0 (`INCONCLUSIVE` if in favour but including 0, otherwise `FAIL`) |
| `H2 PASS` | for the new network, coverage at 10% of five-band EWAE exceeds fwIoU's, paired interval above 0 |

Reported whatever the outcome: the same against mIoU and GT-only mIoU; the comparisons restricted to images where both
predictions have fwIoU above 0.8 and 0.9; full-resolution mIoU; label-free rankings.

## Notebook 35: a strong network on MyFoodRepo

Fixed on 2026-10-20, before training. Data preparation, evaluation set and crop identical to notebook 23 (its cells are
reused unchanged). Mask2Former Swin-B (from `facebook/mask2former-swin-base-ade-semantic`), 40,000 iterations of 8 at
the 512 crop; density table and its released tie-aware five bands as fixed before notebook 23.

| Result | Condition |
|---|---|
| `GATE` | ground-truth crop counts identical to `mfr8_crop.npz`; dataset mIoU of the new network at least 25, else `WEAK` |
| `M1 PASS` | over comparisons of the new network with each of the eight baselines, five-band EWAE inverts less than fwIoU, 95% paired image-bootstrap interval of the difference excluding 0 (`INCONCLUSIVE` / `FAIL` as above) |
| `M2 PASS` | for the new network, coverage at 10% of five-band EWAE exceeds fwIoU's, paired interval above 0 |

Reported whatever the outcome: the same against mIoU and GT-only mIoU; images whose ground truth and both predictions
contain at most one food class, the same one, and the rest; the constant-density (net food area) measure.

**Outcome of notebook 35 (run 2026-10-21, A100 80 GB; report `report_35_myfoodrepo_strong_A100.txt`).** Ground-truth
crop counts identical to `mfr8_crop.npz`. Dataset mIoU 16.29 (16.43 over classes present in the ground truth), below 25
→ gate `WEAK`: the network adds an architecture, not accuracy. Over 22,261 comparisons with the eight baselines,
five-band EWAE inverts 0.122 against fwIoU 0.269 and mIoU 0.334, difference to fwIoU +0.147 [0.136, 0.157] → `M1 PASS`.
Coverage at 10%: 49.8 against 32.2 for fwIoU, difference +17.6 [15.0, 19.8] → `M2 PASS`. Intervals recomputed from the
saved counts with the notebook's analysis code (the report prints the verdicts only).

## Notebook 36: NutritionVerse-Real inventory

No measure and no target. Downloads the release and describes its files, tables and annotations, so that the criteria
and the density table of a second weighed-dish test can be fixed before any network is trained.

**Outcome of notebook 36 (run 2026-10-21).** 905 photographs with COCO polygon masks (4,392 instances, 44 food
categories) of 229 dishes, mostly four views each; per-dish metadata for 251 dishes with the weight and energy of every
item (45 item types, one energy density per type, from 16 to 480 kcal per 100 g). Mask and metadata names differ for
variants of the same food (sushi rolls, apples, bread loaves, granola bars, tuna rice balls, steak pieces).

## Notebook 37: a second weighed-dish test on NutritionVerse-Real

Fixed on 2026-10-21, after the inventory of notebook 36 and before any network was trained on this dataset. Training
and analysis code are those of notebook 30; the full specification is in the notebook's configuration cell.

* Classes: mask and metadata names mapped to groups, merging only variants of the same food (the four Costco sushi
  rolls; steak and steak piece; red and red-yellow apple; Costco and plain tuna rice ball; full and half bread loaf;
  half and whole shrimp salad roll; the three granola bars).
* Evaluation images: those whose mask groups equal the dish's metadata groups (*complete*); others train only.
* 5 folds over dishes (seed 42); the eight networks and recipe of notebook 30 at 480 × 640 (portrait photographs
  turned to landscape).
* Target T = |Σ_c |P_c| q_c − E|, E the dish's total weighed energy, q_c the median energy per pixel of group c over
  the complete training images of the fold. Measure: signed five-band EWAE from pooled composition densities ρ_c of
  the training dishes.

| Result | Condition |
|---|---|
| `GATE` | at least 400 complete images and at least 6 networks in every fold, else `WEAK` |
| `P1 PASS` | per-image inversion against T lower than fwIoU, 95% interval of the difference from a paired bootstrap over dishes (1,000 resamples) excluding 0 (`INCONCLUSIVE` if in favour but including 0, otherwise `FAIL`) |
| `P2 PASS` | coverage at a 10% budget higher than fwIoU, interval above 0 (same labels) |

Reported whatever the outcome: the same against mIoU and GT-only mIoU; the measure from q_c; unbanded tables; the
table-based target; leaving out one network at a time.

**Outcome of notebook 37 (run 2026-10-21, A100 80 GB; report `report_37_nutritionverse_real_weighed_A100.txt`).**
877 usable images (19 dropped: missing file or orientation disagreeing with the annotation), 808 complete, all 40
fold runs → `GATE OK`. Perfect masks: median |Ê(G) − E| / E = 35.5%. Inversion against T: five-band EWAE 0.440, fwIoU
0.449, mIoU 0.451; difference to fwIoU +0.009 [−0.005, +0.023] → `P1 INCONCLUSIVE`. Coverage at 10%: 20.5 against
20.3, difference +0.2 [−2.6, +2.5] → `P2 FAIL` as printed by the notebook, which decided on the bootstrap mean (−0.1); under the rule above, applied to the difference of the two rates as for every other criterion, the label is `P2 INCONCLUSIVE` (not met under the article's sign-neutral rule). The article reports it as inconclusive. Leaving out any one network: every inversion interval includes 0.
Post hoc analyses (notebook 38) are not part of the criteria.

**Outcome of notebook 34 (training and inference run 2026-10-20, A100 80 GB, report `report_34_foodseg_high_accuracy_A100.txt`; its analysis cell stopped because the cached count files were missing, and the values below, with the original table, were computed from the cached counts and are reproduced in `report_45_foodseg103_results_from_cache_CPU_original_table.txt`).** Gate met:
ground-truth crop counts identical to the cache; dataset mIoU 52.93 on the evaluation crop and 52.36 at full
resolution → `HIGH ACCURACY`. Over 27,755 comparisons with the eleven released networks and the two of notebook 32,
five-band EWAE inverts 0.212 against fwIoU 0.306 and mIoU 0.352, difference to fwIoU +0.094 [0.082, 0.107] → `H1 PASS`.
Coverage at 10%: 35.4 against 32.2 for fwIoU, paired interval [−0.41, +6.06] → `H2 FAIL`.

## Notebook 44: SegFormer-B5 on MyFoodRepo, long schedule

Fixed on 2026-10-22, before training. A second attempt at the gate of notebook 35, with the same data preparation,
evaluation set, crop, table and bands, and the same criteria (`GATE` at 25 dataset mIoU, `M1`, `M2`, and the same
reported-whatever-the-outcome items; additionally, descriptively, mIoU over the classes that occur in at least 20
evaluation images). Network: SegFormer-B5 from `nvidia/segformer-b5-finetuned-ade-640-640`, 80,000 iterations of 8 at
the 512 crop, AdamW 6e-5 (head ×10), poly schedule with 1,500 warm-up iterations. If the gate is again not met, the
network is reported like notebook 35's, as an architecture rather than accuracy.

**Outcome of notebook 44 (run 2026-10-22, A100 80 GB; report `report_44_myfoodrepo_segformer_b5_A100.txt`).**
Ground-truth crop counts identical to `mfr8_crop.npz`. Dataset mIoU 24.39, below 25 → gate `WEAK` (42.8 over the
classes present in at least 20 evaluation images, against 37.8 for SegFormer-B2). Over 22,325 comparisons with the
eight baselines, five-band EWAE inverts 0.128 against fwIoU 0.274 and mIoU 0.330, difference to fwIoU +0.147
[0.135, 0.158] → `M1 PASS`. Coverage at 10%: 48.9 against 29.8 for fwIoU, difference +19.1 [16.7, 21.7] → `M2 PASS`
(oracle 51.4). Intervals recomputed from the saved counts (10,000 paired image-bootstrap resamples).

## The density table (22 Oct 2026)

All criteria above were evaluated with the original FoodSeg103 table, which was assigned from the class names with an
AI assistant. The article uses the USDA SR28 table (`data/energy_density_table_sr28.csv`). Re-evaluated with SR28
(notebook 45 and the notebooks run with `FOODSEG_TABLE` set to the SR28 table, post hoc), every verdict is unchanged except the beverage criterion of notebook 22
(coverage changes by at most one point when beverages and *other ingredients* are removed), which is met with SR28 (30.95 -> 31.80) and was not
with the original table; the crossed-table (Nutrition5k) criterion of notebook 20, run with SR28, is met (released models: five-band SR28 measure against a Nutrition5k target 0.076 [0.071, 0.082], Nutrition5k measure against an SR28 target 0.059 [0.055, 0.063], mIoU 0.373). The model-selection criterion of notebook 18, recomputed with its own definition (notebook 46), gives +1.7
[−18.0, +36.6] points with the original table and −10.9
[−42.4, +33.1] with SR28 (five-band 87.4% against leaderboard mIoU 98.3% of subsets; mIoU's top model correct): the
verdict, no change, is the same, but under SR28 the estimate favours mIoU. The per-model coverage criterion of
notebook 32 holds with SR28 ([+4.8, +12.7] for SegFormer-B5, [+4.4, +11.5] for Mask2Former), the label-free one
does not ([−6.1, +0.8], [−2.3, +3.7]), and the coverage criterion of notebook 34 is not met (+2.0 [−1.3, +5.4]).
Tally with SR28 over the 28 entries of the register before notebook 49: 15 met, 7 not met (two of them accuracy
gates), 1 inconclusive, 1 no change, 4 exploratory; notebook 49 adds two (below). With the 263 largest MyFoodRepo classes matched to SR28 (notebook 46,
post hoc), every MyFoodRepo verdict is the same. The MyFoodRepo table, also assigned from the class names with an AI assistant, was frozen by
its hash before training and is unchanged. The analyses of notebooks 35 and 44, whose accuracy gate was not met, are
reported as exploratory.

## Notebooks 38–43: post hoc

Notebooks 38 to 43 contain no pre-specified criterion. Notebook 43 re-chooses k on one random half of the
FoodSeg103 test split and reports the other half (20 splits); it is post hoc and descriptive. Notebook 39 also converts the interval-based primary criteria
above to Holm-adjusted p-values (normal approximation to the reported intervals); every criterion that was met remains
significant at 0.05.



## FoodSeg103 models on weighed dishes (notebook 49)

Written into the notebook on 25 October 2026, after notebooks 30 and 37 had been reported and before notebook 49 was run.
Result: primary PASS (+5.7 points [4.2, 7.3]); secondary INCONCLUSIVE (+2.6 [−0.2, 5.4], 2,000 resamples; the run used
300 and gave [−0.0, 5.4]). Register tally with SR28 over its 30 entries at that point: 16 met, 7 not met (two of them accuracy gates),
2 inconclusive, 1 no change, 4 exploratory (notebook 37's coverage criterion counted as printed; see notebook 57
below for the final tally).

- Primary: against the weighed energy of the annotated ingredients (970 Nutrition5k dishes with complete nutrition), five-band EWAE from the FoodSeg103 SR28 table, computed in the FoodSeg103 vocabulary, has a lower per-image inversion rate than fwIoU; the 95% paired dish-bootstrap interval of the difference excludes 0 (`PASS`; `INCONCLUSIVE` if in favour but including 0; otherwise `FAIL`).
- Secondary: the same for coverage at a 10% budget.
- Descriptive: the same against the change in the estimate caused by segmentation, and the unweighted area error as a knowledge-free reference.

## Notebook 57: a second training seed and a depth-based estimator on Nutrition5k

Written into the notebook's first cell in October 2026, after notebooks 30, 49 and 53 had been reported and before
notebook 57 was run (all at the 95% level, paired bootstrap over dishes, 2,000 resamples). The networks are retrained
with seed 43 on the same five folds as notebook 30; the overhead depth map of every dish gives a volume estimator
(food height above a plane fitted to the background, times the pixel footprint, times the category's median weighed
energy per unit volume on the training dishes of the fold).

- **D1 (seed).** Against the area-based weighed target of notebook 30, five-band EWAE from the composition table
  inverts fewer comparisons than fwIoU, interval excluding zero.
- **D2 (depth, primary).** Against the volume-based weighed target |Ê_V(P) − E|, five-band EWAE (areas, composition
  table) inverts fewer comparisons than fwIoU, interval excluding zero.
- **D3 (depth, secondary).** The same for coverage at a 10% budget.
- Reported without a criterion: the volume estimator's own error with perfect masks; a depth-aware EWAE; the
  segmentation-caused volume target; networks resampled together with dishes.

**Outcome (run 2026-10-27, A100; report `report_57_n5k_depth_seed2_A100.txt`).** D1 met (+2.4 [1.1, 3.9]); D2 met
(+2.9 [1.5, 4.3]); D3 not met (−1.5 [−3.9, 0.6]). With perfect masks the volume estimator is less accurate than the
area-based one (29.7% against 18.7%), so the article reports D2 but does not count it as support.

**Register tally before notebook 66** (Supplementary Section S9, SR28): 33 entries, 18 met, 7 not met (two of them accuracy
gates), 3 inconclusive (notebook 37's coverage criterion relabeled under its own rule; not met under the
sign-neutral rule that the article uses), 1 no change, 4 exploratory.

**Multiplicity analysis.** Holm within test families (a)–(d) with add-one bootstrap p-values (notebooks 61–62)
is in Supplementary Section S9, Tables S101–S102; it supersedes the adjustments of notebooks 39, 41, 59 and 60. Notebook 66's C1–C3 form a fifth family, (e), adjusted on their own (Supplementary Section S5.2).

## Notebook 66: pre-specified test of the post hoc findings on new folds and a new seed

Written on 29 October 2026, after the article's post hoc analyses (notebooks 55–65; status after) and before notebook 66 was run.
The five folds over the Nutrition5k dishes are redrawn (`fold_seed` 2027; earlier runs used 42) and the eight networks
of notebook 30 are retrained with `train_seed` 44, so no analysis has seen these partitions or networks. Target: the
weighed target W of notebook 30, |Ê(P) − E_W|, with each fold's calibrated per-pixel table. Statistic: per-image
inversion; paired bootstrap over dishes, 10,000 resamples, two-sided p by the add-one rule; Holm adjustment over C1–C3;
minimal important difference 1.0 percentage point. A criterion is **met** when the lower end of its 95% interval is
above zero, its Holm-adjusted p is below 0.05 and its point estimate is at least 1.0 point.

- **C1 (primary).** Ranking by the estimator's own change |Ê(P) − Ê(G)| inverts fewer comparisons than fwIoU.
- **C2.** Five-band EWAE from SR28 (FoodSeg103 classes matched to the Nutrition5k categories as in notebook 49) inverts
  fewer comparisons than fwIoU.
- **C3.** The same measure inverts fewer comparisons than the unweighted area error.
- Reported without a criterion: the composition-table measure of notebook 30 against fwIoU, coverage at a 10% budget,
  and intervals with networks resampled together with dishes.

The analysis cell was tested before the run on the cached counts of notebook 30's second run (which these criteria do
not concern).

**Outcome (A100 run 2026-10-29; reports `report_66_n5k_confirmatory_A100.txt` and
`report_66_n5k_confirmatory_A100_analysis.txt`).** The run trained all forty fold networks and saved
`confirm_counts.npz`, then stopped in the analysis cell because `energy_density_table_sr28.csv` was missing from the data
folder; the cell, unchanged, was run on a CPU on the saved counts (`tools/confirmatory_analysis_from_counts.py`). 18.9% of the
dishes kept their fold. C1 met (+3.8 [2.1, 5.5], Holm p ≤ 0.0006, the smallest resolvable with three tests and 10,000 resamples); C2 met (+1.9 [0.4, 3.5], Holm p = 0.014); C3 met
(+1.9 [0.8, 3.1], Holm p = 0.001). With networks resampled too (descriptive): C1 [1.3, 6.2], C2 [−0.2, 4.0],
C3 [−0.1, 4.0]. The composition-table measure of notebook 30, repeated: +2.3 [0.8, 3.8] (descriptive).

**Register tally after notebook 66** (SR28): 36 entries, 21 met, 7 not met (two of them accuracy gates),
3 inconclusive, 1 no change, 4 exploratory.

## Notebook 68: a FoodSeg103 network at published accuracy on the weighed dishes

Written on 30 October 2026, after the results of notebook 49 on the same dishes (status after), before notebook 68 was run and before any prediction of the Mask2Former Swin-L (notebook 34)
on a Nutrition5k image was generated. The criteria were not lodged with an external registry before the run. Data, label mapping, estimator, folds and weighed target as in notebook 49; the
Swin-L is run with the test-time setting of notebook 34. Statistic: per-image inversion over the eight comparisons per
dish between the Swin-L and each baseline of notebook 49; paired bootstrap over dishes, 10,000 resamples, two-sided p by
the add-one rule; Holm adjustment over P1 and P2; minimal important difference 1.0 percentage point. A criterion is
**met** when the lower end of its 95% interval is above zero, its Holm-adjusted p is below 0.05 and its point estimate is
at least 1.0 point.

- **P1 (primary).** Five-band EWAE from the FoodSeg103 SR28 table, computed in the FoodSeg103 vocabulary, inverts fewer
  comparisons than fwIoU.
- **P2.** The same measure inverts fewer comparisons than fwIoU over food categories.
- Reported without a criterion: the Swin-L's dataset mIoU on the categories and unmatched share; all 36 pairs of the
  nine networks; coverage at a 10% budget; the segmentation-caused target; the median change its segmentation causes.

The analysis cell was tested before the run on notebook 49's cached counts with a copy of one baseline standing in for
the Swin-L (a functional test whose numbers carry no information).

**Outcome (A100 run 2026-11-02; reports `report_68_swin_l_on_weighed_dishes_A100.txt` and
`report_68_swin_l_on_weighed_dishes_A100_analysis.txt`).** The run ran the Swin-L on all 1,056 images and saved
`swinl_on_n5k_counts.npz`, then stopped in the analysis cell because `foodseg_on_n5k_counts.npz` was not in its data
folder; the cell, unchanged, was run on a CPU on the saved counts (`tools/swin_l_analysis_from_counts.py`). The Swin-L
reaches 29.5 mIoU on the Nutrition5k categories (baselines 11.1 to 21.0). P1 met (+4.1 [2.0, 6.2], Holm p ≤ 0.0004);
P2 not met (+1.1 [−1.3, 3.5], Holm p = 0.36). Over all 36 pairs of the nine networks (descriptive), +5.3 [3.9, 6.7]
over fwIoU. Coverage at 10% of the Swin-L's dishes (descriptive): EWAE 22.4%, fwIoU 28.3%.

**Register tally after notebook 68** (SR28): 38 entries, 22 met, 8 not met (two of them accuracy gates),
3 inconclusive, 1 no change, 4 exploratory. Holm family (f) holds P1 and P2.

## Sources of the p-values in the register-wide Holm adjustment

Notebooks 70, 71 and 75 adjust all 27 interval-based criteria together (notebook 75 is the version the article reports). The p-values they enter are taken from the reports
in `reports/`: for the criteria of notebooks 19, 23–24, 30, 32, 34, 35, 37, 44, 49 and 57, the add-one bootstrap p of
block `FE_criteria_families_plus_rule` of `report_62_additional_controls_c_CPU.txt` (rounded; family (c) and, for 49
and 57, family (b)); for notebook 66, `report_66_n5k_confirmatory_A100_analysis.txt`; for notebook 68,
`report_68_swin_l_on_weighed_dishes_A100_analysis.txt`. Notebook 71 recomputes the rows of notebooks 30 and 66 with
plate chains resampled. The p of test 1 entered here is that of its re-run (run 2); the p of run 1 from its recorded
interval (normal approximation, about 0.0002, notebook 73) is smaller and changes no adjusted verdict.
Notebook 75 recomputes the weighed-dish p-values with 100,000 resamples of plate chains; the article quotes those
values (C2: adjusted p = 0.175 over all 27 criteria, 0.12 over the 14 weighed-dish criteria).
