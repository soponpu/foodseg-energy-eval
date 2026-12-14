# Data

All notebooks read from and write to the folder given by `FOODSEG_DATA` (default `../data`, this folder).

## Files in this folder

| File | Content |
|---|---|
| `energy_density_table_sr28.csv` | the table of the article: USDA SR28 energy density (kcal per 100 g) of the 103 FoodSeg103 classes, record number (`source`) and quantile band at k = 2, 3, 5 |
| `energy_density_table.csv` | the original table, assigned from the class names with an AI assistant (Supplementary Section S1); used with `FOODSEG_TABLE=energy_density_table.csv` |
| `foodseg103_sr28_mapping.csv` | each FoodSeg103 class matched by name (as the food is served) to a USDA SR28 entry: NDB number, description, kcal per 100 g, the original table's value, a note on the choice and the match quality (`exact`: the food in a state in which it is commonly served; `close`: the same food raw where it is usually cooked, or a representative member of a generic class whose members differ in energy; `weak`: the 12 composite or unmatched classes of Table S84) |
| `energy_density_table_sr28_cooked.csv` | the SR28 table with onion, pepper, bean sprouts, white button mushroom and shiitake matched to cooked SR28 entries and the bands recomputed; used with `FOODSEG_TABLE=energy_density_table_sr28_cooked.csv` (notebooks 45, 77) |
| `sr28_energy.csv` | energy (kcal per 100 g) of the 8,789 SR28 foods with NDB number, food group and description (USDA, public domain); read by `tools/nutrition5k_sr28_screen.py` and, without `SR28_DIR`, by `tools/mfr_sr28_mapping.py` |
| `nutrition5k_sr28_screen.csv` | each of the 207 Nutrition5k ingredients with its SR28 match (`match`: `reviewed` for the 139 entries chosen by hand, `name` for the 68 name matches that were checked and kept), both values, their ratio and a flag for values that differ from the SR28 entry for the food as served (`tools/nutrition5k_sr28_screen.py`) |
| `myfoodrepo/mfr_energy_density_table.csv` | MyFoodRepo table assigned from the class names with an AI assistant and frozen by its SHA-256 before any network was trained (checked by notebook 24) |
| `myfoodrepo/mfr_energy_density_table_sr28.csv` | the same with the 263 classes of `mfr_sr28_mapping.csv` set to their SR28 values and the bands recomputed (notebook 46) |
| `myfoodrepo/mfr_classes_by_area.csv` | MyFoodRepo classes ranked by ground-truth pixel area in the evaluation crop |
| `myfoodrepo/mfr_eval_images.csv` | the 3,000 MyFoodRepo evaluation images (split, image id, file name), fixed before training (notebook 23); identical to the `split` and `image_id` arrays of `mfr8_crop.npz` |
| `mfr_sr28_mapping.csv` | the 263 MyFoodRepo classes that cover 90% of ground-truth food pixels matched to SR28 entries (match quality exact/close/weak; built by `tools/mfr_sr28_mapping.py`) |
| `nutrition5k_ingredient_densities.csv` | energy per 100 g of each Nutrition5k ingredient (derived from the Nutrition5k metadata, CC BY 4.0) |
| `llm_band_elicitation.csv` | energy per 100 g and a five-level band assigned by a language model from the class names alone (prompt in `docs/llm_band_elicitation_prompt.md`; notebooks 31, 33) |
| `llm_band_elicitation_repeats.csv` | five further elicitations with the same prompt (notebook 33) |
| `llm_band_elicitation_other_models.csv` | the same elicitation by other language models (notebook 42) |
| `nutritionverse_real/nutritionverse_dish_metadata3.csv` | NutritionVerse-Real per-dish table (weight, energy and nutrients of every item; Kaggle version 2), redistributed unchanged under CC BY-NC-SA 4.0 so that the CPU notebooks need no Kaggle account |
| `sr28_second_coder_sheet.csv` | the 103 FoodSeg103 classes without the released SR28 matches, for an independent second coder (`tools/second_coder_agreement.py`) |
| `sr28_second_coder_round1.csv` to `sr28_second_coder_round4.csv` | the second coder's SR28 record and energy density for the 102 matched classes; round 1 blind, rounds 2 to 4 after rule feedback (Section S5.2) |
| `sr28_second_coder_feedback_round1.csv` to `_round3.csv` | the entries returned to the coder after rounds 1 to 3, with the rule each broke (the released entry is not shown) |
| `energy_density_table_coder2.csv`, `energy_density_table_coder2_round1.csv` | the second coder's tables of round 4 and round 1, in the format of `energy_density_table_sr28.csv` |
| `MANIFEST.sha256` | SHA-256 of every file in the release assets `cache_area_counts.zip` and `weighed_counts.zip` (checked by `tests/test_archives.py`) |

Density tables have the columns `class_id` (1–103; 0 = background, density 0), `class_name`, `kcal_per_100g`,
`band_k2`, `band_k3`, `band_k5` (1 = least dense) and `nutrition5k_match` (`exact`, `approximate`, `none`). Bands are
quantiles over the 103 classes (`np.digitize`, right-open). In the SR28 table, *other ingredients* (class 103), which
is not a single food, receives the median of the 102 matched values.

## Files written by the notebooks

```
ann_dir_test/test_<id>.png        FoodSeg103 test masks, label values 0–103 (notebook 01)
img_dir_test/test_<id>.jpg        FoodSeg103 test photographs (notebook 01)
preds/<model>/<model>_<id>.png    predictions of the eight baselines on the 512 x 512 evaluation crop (notebooks 06, 09)
preds_120/<model>/...             predictions of the 120-epoch set (notebook 13)
preds_zoo/<model>/<model>_<id>.png
                                  predictions of the eleven released checkpoints at full resolution (notebook 18)
results/cache_area_counts/        per-image, per-class pixel counts (notebooks 19, 21, 23, 26, 32, 34, 35, 44; the files of 26 are not in the supplied cache)
results/<notebook>/               reports and CSV files of notebooks 18 onwards
report_<notebook>.txt, <notebook>__*.csv
                                  reports and CSV files of notebooks 01–17
```

`<id>` is the position of the image in the FoodSeg103 test split; every notebook parses it from the part of the file
name after the last underscore.

## Cached pixel counts (`cache_area_counts.zip`, `weighed_counts.zip`)

Both archives are assets of the GitHub release of this repository; `MANIFEST.sha256` in this folder lists the SHA-256
of every file they contain (checked by `tests/test_archives.py`).

| File | Content | Written by |
|---|---|---|
| `zoo11_cropfull.npz` | the eleven released FoodSeg103 models, evaluation crop and full resolution | 19 |
| `old8_crop.npz` | the eight baselines trained for this study | 19 |
| `boundary_old8_all.npz`, `boundary_zoo11_all.npz` | Boundary IoU, boundary F1 and weighted IoU at every parameter | 21 |
| `mfr8_crop.npz` | the eight MyFoodRepo baselines | 23 |
| `strong_counts.npz` | SegFormer-B5 and Mask2Former Swin-B on FoodSeg103, with soft areas and entropy | 32 |
| `mask2former_swin_l_hr_counts.npz` | Mask2Former Swin-L at published accuracy | 34 |
| `mask2former_swin_b_mfr_counts.npz`, `segformer_b5_mfr_counts.npz` | the MyFoodRepo networks | 35, 44 |
| `hand_counts.npz` | the eight networks on the weighed Nutrition5k dishes, with folds and categories | 30 |
| `nvreal_counts.npz` | the eight networks on NutritionVerse-Real, with dishes, folds and weighed energy (CC BY-NC-SA 4.0, as the source dataset) | 37 |
| `foodseg_on_n5k_counts.npz` | the eight FoodSeg103 baselines on the weighed Nutrition5k dishes: `PFc` FoodSeg103 classes, `TPc`/`PRc`/`GAc` Nutrition5k categories plus unmatched | 49 |
| `hand_counts_1.npz`, `confusion_counts.npz` | Nutrition5k networks retrained to record per-image confusion matrices (run 3) | 53 |
| `nvreal_counts_1.npz`, `confusion_counts_1.npz` | the same for NutritionVerse-Real (CC BY-NC-SA 4.0) | 54 |
| `depth_counts.npz` | the Nutrition5k networks trained with seed 43, with per-image, per-class volumes above the table plane | 57 |
| `confirm_counts.npz` | the Nutrition5k networks retrained on new folds (fold seed 2027) with seed 44, with folds and per-image volumes | 66 |
| `swinl_on_n5k_counts.npz` | the Mask2Former Swin-L of notebook 34 on the weighed Nutrition5k dishes: `PF` FoodSeg103 classes, `TP`/`PR`/`GA` Nutrition5k categories plus unmatched | 68 |

Notebook 26 also writes `old4_120_crop.npz` (the four 120-epoch models), `confusion_crop.npz` (confusion matrices per
model) and `class_borders.npz` (class-border counts over the ground truth) from the masks and predictions; no other
notebook reads them, and they are not part of the supplied cache.

Each pixel-count file holds `TPc` (true positives) and `PRc` (predicted area) indexed `[image, model, class]`, `GAc`
(ground-truth area) indexed `[image, class]`, `tags` (model names) and `ids` (image ids); `TPf`, `PRf`, `GAf` hold the
same at full resolution where available. FoodSeg103 files have 104 classes and MyFoodRepo files 499, background
included. The boundary files hold `BIoU`, `BF` and `wIoU` indexed `[image, model, parameter]`, with the parameter
values in `frac`, `theta` and `tau`.

`energy_error` and the measures built from a density table are in pixels × kcal per 100 g, the energy error of a
mask up to a constant factor that converts area to mass, which changes no ranking.

The weighed-dish notebooks (28 onwards) also read `ingredient_nutrition.csv` and `dish_nutrition.csv`
(annotations of Hand et al., 2026, CC BY 4.0, cloned by notebook 28 from
`github.com/liamhand/ingredient-level-nutrition-regression`) and `nutritionverse_dish_metadata3.csv`
(NutritionVerse-Real; included in `nutritionverse_real/`, and also downloaded by notebook 36; notebooks 37 and 54
also read its `_annotations.coco.json` and `dish_items_by_group.csv`). The two files of Hand et al. and the
NutritionVerse-Real annotations are not redistributed here.
