# Food Image Segmentation Metrics Track Dietary Energy Error Weakly When Estimator Error Dominates

Code and data for the article *Food Image Segmentation Metrics Track Dietary Energy Error Weakly When Estimator Error Dominates* (S. Phumeechanya and P. Sermwuthisarn; submitted to IEEE Access).

The repository holds the notebooks that compute every number reported in the article and its Supplementary Material except run 1 of notebook 30,
and the reports behind most quoted results; the section *Reports* lists the exceptions. It also holds a reference
implementation of the energy-weighted area error (EWAE), the energy-density tables, and tests. Code that only draws
figures or typesets tables is not included.

Repository: https://github.com/soponpu/foodseg-energy-eval (release v1.0)

## Contents

```
notebooks/      78 notebooks, numbered approximately in the order in which they were run (01_ ... 78_)
reports/        the reports behind most quoted results (plain text; reports/README.md explains their words)
energy_eval.py  reference implementation (checked against the notebooks, which define their own helpers)
tests/          unit tests, agreement of energy_eval.py with the notebooks, Table 7 and checked values of Tables 1, 4 and S103 (see pytest below)
tools/          short scripts for analyses that need no notebook (listed below)
data/           energy-density tables and other small input files (data/README.md describes every file)
docs/           criteria fixed in advance, and the prompt of the names-only elicitation
env/            conda environments, including the legacy environment for the released FoodSeg103 checkpoints
```

The code calls the measure NWAE (for example `NWAE_k5`); the article calls it EWAE (five-band EWAE for k = 5). In the recorded criteria, "physical target T" denotes the article's W (not its tabulated target T); other names are mapped in the table below.

Other words in the reports and notebooks and their counterparts in the article:

| Reports | Article |
|---|---|
| triage | budget-limited review |
| leaderboard mIoU | dataset-level mIoU |
| physical, weighed | target W |
| segmentation-attributable | target S (change caused by segmentation) |
| composition | dish per-gram table |
| hidden energy | unmasked energy |
| estimator's own change | task-based change |
| calibrated | the estimator's per-pixel table q_c (not the post hoc recalibration of Section IV-C) |
| `P1 PASS`, `C2 FAIL` and similar | criterion met or not met (register in Section S9) |
| `[H1]`, `[H2]`, `[H4]` (reports 01, 02), `[N1]` to `[N3]` (report 03) | numbered checks named in the section titles of those notebooks |
| variables ending in `55` (for example `M55`) | the FoodSeg103 models scored on Nutrition5k (notebook 49) |

`report_03` has an older header; its last block is skipped because
that run set no measured densities. `report_29` notes that the optional table of notebook 28 was absent in that run,
and `report_49` read its counts from a folder named `cache/` inside the data folder. Notebook 11 also lists the
files of a figshare record (identifier in its `CFG`) and downloads nothing from it.
Notebook names end in `_CPU` or `_A100`: the latter train or run networks and were run on one NVIDIA A100 80GB GPU.
Before release, files were renamed and some explanatory lines were removed from the printed output. The notebooks that run
from the cached counts were executed again after these edits; the notebooks that need a GPU or the exported masks
were not, so their released code has been checked only for syntax and undefined names (Supplementary Section S10).

## Requirements

- Python 3.10 or later (tested with 3.13). For the cache-based notebooks and the tests, `pip install -r requirements_cpu.txt`
  is enough; `pip install -r requirements.txt` or `conda env create -f env/environment.yml` adds the packages for training
  and inference. `env/requirements_cpu_frozen.txt` gives the exact versions with which the cache-based notebooks were re-run.
  `env/requirements_gpu_recorded.txt` gives the versions that the GPU notebooks recorded in their reports.
- A CUDA GPU for notebooks 06, 09, 13, 18, 23, 30, 32, 34, 35, 37, 44, 49, 53, 54, 57, 66, 68. They ran on Google Colab with an A100 80GB; smaller GPUs need a smaller
  batch size. Notebook 18 builds the legacy environment of the FoodSeg103 benchmark code (Python 3.8, torch 1.8.1,
  mmcv-full 1.3.0; `env/environment_legacy.yml` and `env/setup_legacy.sh` describe the same environment).
- Internet access for the notebooks that download data or pre-trained weights: 01, 05 (optional; it falls back to a built-in class list), 06, 09, 11, 13, 18, 20, 23, 27, 28, 30, 32, 34, 35, 36, 37, 44, 49, 53, 54, 57, 66, 68.
- Everything else runs on a CPU. Notebooks 01 to 16, 18, 23, 30, 32, 34 to 37, 44, 53, 54, 57 and 66 install the packages they lack with `pip`
  when they start; the cache-based notebooks install nothing.

## Quick start (CPU, from the cached pixel counts)

```
git clone https://github.com/soponpu/foodseg-energy-eval.git
cd foodseg-energy-eval
pip install -r requirements_cpu.txt
pytest                                   # unit tests; tests that need the release archives are skipped until extracted
```

Download `cache_area_counts.zip` and `weighed_counts.zip` from the release page of this repository, then:

```
mkdir -p data/results
unzip cache_area_counts.zip -d data/results        # gives data/results/cache_area_counts/
unzip weighed_counts.zip -d data/results           # gives data/results/weighed_counts/
git clone https://github.com/liamhand/ingredient-level-nutrition-regression data/hand2026_annotations
git -C data/hand2026_annotations checkout 0997586b5c177fa8f2c0a61eb7f958ab18605362
pytest                                   # now also checks the archives and recomputes Table 7
cd notebooks
jupyter nbconvert --to notebook --execute --output-dir ../executed 78_comparator_dish_size_and_nv_values_CPU.ipynb
```

The last command runs one cache-based notebook; its report is written to
`data/results/78_comparator_dish_size_and_nv_values_CPU/` and can be compared with the one in `reports/`. The notebooks
can also be opened and run cell by cell in Jupyter or Google Colab. With the default settings the data folder is
`data/`; the section *Settings* shows how to use another folder, and *Reproduction* lists every notebook of each
depth.

## Settings

Every notebook reads its inputs from, and writes its outputs to, one data folder:

| Variable | Meaning | Default |
|---|---|---|
| `FOODSEG_DATA` | data folder; inputs are found in it or in any sub-folder | `../data` (this repository's `data/` when a notebook is opened from `notebooks/`) |
| `FOODSEG_TABLE` | density table of the FoodSeg103 classes (read by notebooks 05, 07, 11, 12, 14–22, 25–27, 29, 31–34, 39–43, 45, 47, 49, 68, 74; the others set `CFG["table"]` in their first cell) | `energy_density_table_sr28.csv` (USDA SR28, the article's table); `energy_density_table.csv` gives the original table |
| `FOODSEG_WORK` | scratch folder of the GPU notebooks that unpack large archives | `/tmp/foodseg_work` |
| `FOODSEG_SMOKE` | `1` runs GPU notebooks 30, 32, 34, 35, 37, 44, 49, 53, 54, 57, 66 and 68 on a few images as a functional test (results then have no meaning); 06, 09, 13 and 18 have no such mode, and 23 uses `CFG["smoke_test"]` | unset |
| `FOODSEG103_ZIP_PASSWORD` | password of the FoodSeg103 archive, if notebook 18 is given the encrypted zip of the official release | unset |

Copy the files of `data/` into the data folder (or use `data/` itself). Outputs go to `<data folder>/results/<notebook>/`
(notebooks 18 onwards) or to the data folder itself (notebooks 01–17); each notebook finds the outputs of the
earlier ones by file name.

**Google Colab.** Mount Google Drive in a cell of your own, then set the folder before running the first cell:

```python
from google.colab import drive
drive.mount("/content/drive")
import os
os.environ["FOODSEG_DATA"] = "/content/drive/MyDrive/<your folder>"
```

The notebooks that use Kaggle datasets (MyFoodRepo, NutritionVerse-Real) need a Kaggle API token (`kaggle.json`) in the
data folder or in `~/.kaggle/`.

## Datasets

No images or masks of these datasets are redistributed here; the notebooks download them. Only the NutritionVerse-Real per-dish table is included (see below).

| Dataset | How it is obtained | Used by |
|---|---|---|
| FoodSeg103 | unofficial Hugging Face copy `EduardoPacheco/FoodSeg103`, revision `34e1208e14bc3595d544fc8c3f3c6673253fd9ef` (test split = official validation split, 2,135 images; the released models reproduce their published mIoU on it); official source: the FoodSeg103 project page; notebook 01 exports the test masks | 01, 06, 09, 13, 18, 32, 34 |
| MyFoodRepo (Food Recognition Benchmark 2022, release 2.1) | unofficial Kaggle copy `awsaf49/food-recognition-2022-dataset` as available in October 2026 (the notebooks do not pin a Kaggle version; the evaluation images are listed in `data/myfoodrepo/`); official source: AIcrowd | 23, 35, 44 |
| Nutrition5k | overhead RGB(-D) images downloaded from the public Google Cloud bucket of the dataset (`storage.googleapis.com/nutrition5k_dataset/nutrition5k_dataset/`) | 11, 27 (metadata); 28 onwards (weighed dishes) |
| Ingredient masks of Hand et al. (2026) | cloned from `github.com/liamhand/ingredient-level-nutrition-regression`; the reports record commit `0997586b5c177fa8f2c0a61eb7f958ab18605362`, which should be checked out to reproduce them | 28 onwards (weighed dishes) |
| NutritionVerse-Real (version 2) | Kaggle `nutritionverse/nutritionverse-real/versions/2` (needs a Kaggle token); its per-dish table is included in `data/nutritionverse_real/` | 36, 37, 54; the table: every notebook that uses NutritionVerse-Real |

## Reproduction

The results can be reproduced at three depths. Each notebook writes `report_<notebook>.txt` and CSV files; compare the
report with the one in `reports/`. Bootstrap seeds are fixed, so results computed from the same inputs are identical.
Training on a GPU is not fully bit-reproducible, and library versions changed: retraining the Nutrition5k networks with the same folds and seed
(notebook 53, which recorded segmentation-models-pytorch 0.6.0 where notebook 30 recorded 0.5.0) reproduced three of the
eight networks exactly and changed the test-1 lead from +3.0 to +2.5 points.

### 1. From the cached pixel counts (CPU)

Almost every result on trained networks is a function of per-image, per-class pixel counts (true positives, predicted
area, ground-truth area). These counts are attached to the GitHub release of this repository as two archives (table
below), `cache_area_counts.zip` (FoodSeg103 and MyFoodRepo models) and `weighed_counts.zip` (the weighed-dish
experiments, with the image and dish identifiers); `data/MANIFEST.sha256` lists the SHA-256 of every file in them, and
`tests/test_archives.py` checks the extracted files against it. Extract both into `<data folder>/results/`, so that
`results/cache_area_counts/` and `results/weighed_counts/` exist: notebooks 21, 22, 24, 25, 29, 31, 33 and
`tools/signed_area_control.py` read `results/cache_area_counts/` directly, and the other notebooks and the tests
search the data folder recursively; without them the four Table 7 tests (two model sets × two tables, covering five rows) are skipped. The weighed-dish
notebooks also need `ingredient_nutrition.csv` and `dish_nutrition.csv` of Hand et al. (clone the repository below and
check out commit `0997586b5c177fa8f2c0a61eb7f958ab18605362`, the commit recorded in the reports) and, for
NutritionVerse-Real, `nutritionverse_dish_metadata3.csv` (version 2 of the Kaggle dataset). This per-dish table is
included in `data/nutritionverse_real/` (CC BY-NC-SA 4.0, as the source dataset; SHA-256
29363beac7d948a41a3f3355b71ac06713ccef77b974cdf5cbcb43e5253ace9b), so the CPU notebooks need no Kaggle account;
only notebooks 36, 37 and 54, which read the images, do. Place the two CSV files of Hand et al. (or a clone of their repository, as in the Quick start) in the data
folder. `tools/swin_l_analysis_from_counts.py` finds `swinl_on_n5k_counts.npz` anywhere in the data folder and runs
without torch, transformers or OpenCV.

| Release asset | Content |
|---|---|
| `cache_area_counts.zip` (SHA-256 `084acc7a2c874fb3e31a1b08619dd800443fa288e5258042e7e446a5b51490f6`) | 9 files: the FoodSeg103 and MyFoodRepo models (`zoo11_cropfull`, `old8_crop`, `boundary_*`, `mfr8_crop`, `strong_counts`, `mask2former_*`, `segformer_b5_mfr_counts`) |
| `weighed_counts.zip` (SHA-256 `188f5bf178027d51bfcd299e1fcaf096eb0ff4cddd06be0488209ef87d6a087f`) | 10 files: every weighed-dish run (`hand_counts`, `hand_counts_1`, `depth_counts`, `confirm_counts`, `confusion_counts`, `nvreal_counts`, `nvreal_counts_1`, `confusion_counts_1`, `foodseg_on_n5k_counts`, `swinl_on_n5k_counts`) |

```
pytest                       # unit tests, agreement with the notebooks, Table 7 of the article from the cache,
                             # the first W row of Table 4, the new-fold lead under Table 1 and criteria C1 to C3 of notebook 66,
                             # the 27-criterion Holm family of Table S103 and the Nutrition5k screen tool
FOODSEG_STRICT=1 pytest      # the same, but a test skipped for a missing data file counts as a failure
```

Then run the cache-based notebooks: 21 (with the boundary files of `cache_area_counts.zip`), 22, 24, 25, 29, 31, 33, 38, 39, 40, 41, 42, 43, 45, 46, 48, 50, 51, 52, 55, 56, 58, 59, 60, 61, 62, 63, 65, 67, 69, 70, 71, 72, 73, 75, 76, 77, 78; the first part of notebook 64 (choice of the example images) also runs from the cache. They are independent except that 50, 59,
60, 61 and 62 must run in this order (each reads CSV files of the previous one). Notebook 29 also reads a table written by notebook 28 when it is present and skips those rows otherwise.

A block that fails does not stop a notebook: its line in the STATUS section of the report reads `ERROR` with the reason (for example a missing file) and the other blocks continue. Most reports open with a STATUS section; a run is complete when none of its lines reads `ERROR` (the section *Reports* explains the released GPU reports 32, 34, 66 and 68, which show one).

The analysis cells of notebooks 66 and 68 can be run on their saved counts without a GPU:
`python tools/confirmatory_analysis_from_counts.py` and `python tools/swin_l_analysis_from_counts.py`
(see `tools/`).

### 2. From the masks and predictions (CPU, after the GPU notebooks that write the predictions)

The predictions are written only by GPU notebooks; the released FoodSeg103 weights do not make this step GPU-free,
because notebooks 06 and 09 retrain unless both the checkpoint and its predictions exist.

1. Notebook 01 exports the FoodSeg103 test masks to `ann_dir_test/`.
2. The predictions of the eight baselines are written to `preds/<model>/<model>_<id>.png` by notebooks 06 and
   09 (GPU), those of the 120-epoch set to `preds_120/` by notebook 13, and those of the eleven released
   checkpoints to `preds_zoo/` by notebook 18.
3. Run the remaining CPU notebooks in numerical order. Notebook 19 writes the pixel-count cache of the FoodSeg103
   models, notebook 21 the cache of the boundary-aware measures, and notebook 64 computes the values shown
   in Fig. 1, Fig. 2, Fig. S2 and Fig. S3 (for Fig. S2 it reads the region table written by notebook 02).
   Notebook 74 reads `ann_dir_test/`, `preds/` and `preds_zoo/` directly.

### 3. Training and inference (GPU)

Notebooks 06, 09, 13, 18, 23, 30, 32, 34, 35, 37, 44, 49, 53, 54, 57, 66, 68 train or run the networks and write the caches of step 1. Run them in numerical order; each
skips the models whose checkpoints are already in the data folder. With `FOODSEG_SMOKE=1` the notebooks listed under Settings run end to end on a few
images. Notebooks 06, 09 and 13 stop the training of a model when `CFG["max_minutes_per_model"]` is exceeded and
mark it as stopped early in the report; raise this setting on a slower GPU.

## Notebooks

Needs: *cache*, the cached pixel counts of step 1; *masks*, the exported FoodSeg103 masks and predictions of step 2.
Section: the sections, tables and figures of the article (I–IX) and of the Supplementary Material (S…) that report
the results.

| # | Needs | Analysis | Section |
|---|---|---|---|
| 01 | CPU, internet | export the FoodSeg103 test masks; round-trip check; region shape statistics | III-A |
| 02 | CPU, masks | measures on controlled perturbations of synthetic shapes and real regions | III-A, S3.3 |
| 03 | CPU, masks | boundary adjacency between classes; class-confusion simulation | III-A, V-C |
| 04 | CPU, masks | what each measure tracks (error size against region size); dispersion at equal error | III-A, S3.3 |
| 05 | CPU, masks, optional internet | matched-budget simulation with the density table; noise; thickness | S7 |
| 06 | GPU, internet | train FCN-ResNet50, DeepLabV3-ResNet50 and SegFormer-B0 | V-B, Table S6 |
| 07 | CPU, masks | per-image re-ranking of the eight baselines; cancellation ratio | V-B, V-C, Table 7, S7 |
| 08 | CPU, masks | model selection | VI-A |
| 09 | GPU, internet | train five further baselines | V-B, Table S6 |
| 10 | CPU, masks | budget-limited review of the baselines | VI-B |
| 11 | CPU, internet | density table against the Nutrition5k ingredient table | V-E, S7 |
| 12 | CPU, masks | bootstrap intervals; controls on the knowledge map | V-E, S7 |
| 13 | GPU, internet | retrain four baselines for 120 epochs | V-B, S7 |
| 14 | CPU, masks | per-image re-ranking of the 120-epoch set | V-B, S7 |
| 15 | CPU, masks | within-band share of the error across band partitions | III-C, V-E, S7 |
| 16 | CPU, masks | predicted within-band share; choice of k; structured corruption | V-E, S7 |
| 17 | CPU (output of 11) | verification status of each class against Nutrition5k | S1 |
| 18 | GPU, internet | inference with the eleven released checkpoints; per-image analysis | V-A, S7.2 |
| 19 | CPU, masks | review on the released checkpoints; writes the pixel-count cache | V-A, VI-B, S7, S7.2 |
| 20 | CPU, masks, internet | crossed tables; thickness; dense classes; shuffled densities | V-E, S7 |
| 21 | CPU, cache (boundary files) or masks | parameter sweep of the boundary-aware measures | V-C, S7.3 |
| 22 | CPU, cache | relative target; band representatives; class-level bias; vocabulary exclusions | V-E, VI-B, S7, S9 |
| 23 | GPU, internet | MyFoodRepo: eight baselines; pixel-count cache | V-D, S8 |
| 24 | CPU, cache | MyFoodRepo: per-image and review analysis with criteria fixed before training | V-D, S8 |
| 25 | CPU, cache | controls from the cache: prediction-free review, forms of the target, models as a sample | V, S6.7 |
| 26 | CPU, masks | pixel counts of the 120-epoch set; confusion matrices; class borders | V-B, S7 |
| 27 | CPU, internet | MyFoodRepo table against the Nutrition5k ingredient table | S8 |
| 28 | CPU, internet (Hand et al. masks) | mass per pixel on weighed Nutrition5k dishes | IV, S4.1 |
| 29 | CPU, cache | further checks from the cache | V, VI, S7 |
| 30 | GPU, internet | weighed dishes: Nutrition5k, criteria fixed before training | IV, S4.1 |
| 31 | CPU, cache | definitions of the weighed target; measures given the same knowledge; names-only bands | V-A, V-E, IV, S4.2 |
| 32 | GPU, internet | current architectures on FoodSeg103; label-free review; criteria fixed before training | V-D, S7.7 |
| 33 | CPU, cache | noisy tables, partial orderings, weighed-dish decompositions, external table | V-A, V-E, IV, S7, S4.5 |
| 34 | GPU, internet | Mask2Former Swin-L at published accuracy; criteria fixed before training | V-D, S7.7 |
| 35 | GPU, internet | MyFoodRepo: Mask2Former Swin-B; criteria fixed before training | V-D, S8 |
| 36 | CPU, internet (Kaggle) | NutritionVerse-Real: inventory of the release | S4.3 |
| 37 | GPU, internet | weighed dishes: NutritionVerse-Real, criteria fixed before training | IV, S4.3 |
| 38 | CPU, cache | NutritionVerse-Real: further analyses | IV, S4.3 |
| 39 | CPU, cache | both weighed sets: ordering agreement, calibration, Holm adjustment | V, V-E, IV, S4.3 |
| 40 | CPU, cache | ordering rule on weighed energy; macronutrients, also with three NutritionVerse-Real records from SR28; limits of agreement; ridge; other table as target | V-A, V-E, IV, VII, S7, S5.4 |
| 41 | CPU, cache | interval on the crossing; 10,000-resample intervals; Holm over the post hoc comparisons | V-E, IV, S7, S5.4 |
| 42 | CPU, cache | names-only elicitation by other language models | V-E, S7 |
| 43 | CPU, cache | held-out choice of k; what each review ranking surfaces | V-E, VI-B, S7 |
| 44 | GPU, internet | MyFoodRepo: SegFormer-B5; criteria fixed before training | V-D, S8 |
| 45 | CPU, cache | FoodSeg103 results from the cache with the selected table; coverage against fwIoU times plate energy | III, V, VI, VII, S7 |
| 46 | CPU, cache | statistics and intervals with SR28 | V, VI, S7, S9 |
| 47 | CPU, masks | generalized Wasserstein Dice from per-image confusion matrices | V-A, S7.5 |
| 48 | CPU, cache | weighed dishes with a table not derived from the dishes (SR28); review curves; two-way intervals | IV, VI-B, S6.2 |
| 49 | GPU, internet | FoodSeg103 baselines on weighed Nutrition5k dishes, criteria fixed before the run | IV, S6.1 |
| 50 | CPU, cache | controls on the weighed dishes and FoodSeg103 models: common label space, decomposition, floor, agreement, two-way intervals, food-only references, size of differences, post hoc Holm family | V-E, IV, S6.3, S6.4 |
| 51 | CPU, cache | added fat, mass–area exponent and power-law estimator, network pairs, Holm over the weighed criteria, within-network rank correlation, review bands, mass-aware FoodSeg103 target, repeated-measures limits of agreement | V-E, IV, VI, VII, S6.5 |
| 52 | CPU, cache | kilocalories of inverted pairs, knowledge-equipped references on weighed dishes, predicted-mask limits of agreement, weighed-target review | IV, VI-B, VII, Fig. S1, S6.6, S2 |
| 53, 54 | GPU, internet | retraining of the weighed-dish networks with confusion matrices for the Wasserstein Dice | IV, S6.6 |
| 55 | CPU, cache | intervals over networks for Table S4, tolerance tied to the dish, variance decomposition, signed bias, estimator-matched and scale-normalized measures | IV, S6.7 |
| 56 | CPU, cache | difference of leads between the two weighed-dish sets, kilocalories of the comparisons each measure alone orders correctly, \|ΔW\|-weighted inversion, lead against the accuracy of a model pair | V-A, IV, S6.8 |
| 57 | GPU, internet | Nutrition5k: a second training seed and a depth-based (volume) estimator, criteria fixed before the run | IV, VII, S5.1 |
| 58 | CPU, cache | SR28 boundary-aware sweeps, thickness with measured residuals, original table against SR28 | V-C, V-E, S7.3, S7.6, S1.1 |
| 59 | CPU, cache | mass screen, implied density of the depth volumes, portions and views, ties (Holm test families superseded by notebooks 61–62) | III-A, V, V-E, IV, S6.9 |
| 60 | CPU, cache | bootstrap p-values for the 30 notebook-50 rows of the post hoc family; Holm over all 45 (superseded by notebook 61) | S9 |
| 61 | CPU, cache | Holm test families and post hoc family with 10,000 resamples, best mask-only references, Wasserstein Dice with background cost, ranks, pooled runs | Table S4, V, V-E, IV, S5.5, S9 |
| 62 | CPU, cache | model selection on weighed energy, systematic bias, lead by size of difference, attainable gap, macronutrient rows with 10,000 resamples, add-one p-values | Table S4, V, V-E, IV, VI-A, S6.10, S9 |
| 63 | CPU, cache | NutritionVerse-Real with one view per dish | IV, S4.4 |
| 64 | CPU, masks | choice of the example images of Fig. 1, Fig. 2 and Fig. S3 (from the cache) and of the region of Fig. S2; values shown in Fig. 1, Fig. 2, Fig. S2 and Fig. S3 (from the exported masks and predictions) | Fig. 1, 2, S2, S3, S3.4 |
| 65 | CPU, cache | further weighed-dish analyses: dish-and-network intervals, inversion beyond the noise of the weighings, Kendall tau, review outcome in kilocalories, NutritionVerse-Real with dishes weighted equally | Table 1, IV-C, IV-D, IV-E, VII, S6.11 |
| 66 | GPU, internet | pre-specified test of the post hoc findings on new folds and a new seed, criteria fixed before the run | Table 1, IV-C, VII, S9, S5.2 |
| 67 | CPU, cache | common pair set and per-dish rates, pooled runs with networks resampled, SR28 matching on the weighed target, random coverage ties, sign of the estimator's error, kilocalories removed by review | IV-C, IV-B, IV-E, VII, S6.11 |
| 68 | GPU, internet | the Mask2Former Swin-L of notebook 34 on the weighed Nutrition5k dishes, criteria fixed before the run | Table 1, IV-D, S9, S5.2 |
| 69 | CPU, cache | permutation null of the class ordering, segmentation-caused target with networks resampled, estimator's own error against the change caused by segmentation, mass against area within categories | Fig. 3, Fig. S5, Table S75, IV-A, IV-B, IV-C, IV-E, S4.6 |
| 70 | CPU, cache | oracle of review, lead by sign of b and by what dominates, leave-one-network-out ranges, tables outside the SR28 matching, composition jitter, band agreement, register-wide Holm, lead over the strongest mask-only measure | Tables 1, 5 and 6, III-B, III-D, IV-C, IV-E, VII, S6.12 |
| 71 | CPU, cache | plate chains on Nutrition5k, chain-cluster intervals and register-wide Holm, sibling-free test dishes, share of overestimated dishes, ordering-preserving controls, intervals with networks also resampled, SR28 against the training dishes' values, model-level Kendall tau, model selection, mass–area attenuation | Table 1, III-D, IV-A, IV-C, VI-A, VII, S5.3 |
| 72 | CPU, cache | tolerance-calibrated inversion, ratio of b to s over chains and its decomposition, leave-one-network-out jackknife t-intervals, run-to-run spread, cooked classes, cut-sensitive uncertain classes, NutritionVerse-Real energy check | Table 1, III-D, IV-B, IV-C, IV-D, IV-E, V, S4.7 |
| 73 | CPU, cache | per-image mIoU variants and fwIoU weighted by energy on the weighed dishes and on FoodSeg103; lead by closeness of the two predictions; heterogeneity between the weighed sets; unmasked energy; ties at the review cut | Tables 1 and 7, III-D, IV-B to IV-E, V-C, S6.13 |
| 74 | CPU, masks | boundary-aware measures aggregated over ground-truth classes and by area; Wasserstein Dice with food-background cost set by density | V-A, V-C, S7.4 |
| 75 | CPU, cache | calibration scale of the estimator; pooled runs; ratio of b to s; unmasked energy allocated to cooked ingredients; dietary energy-density categories; weak networks and absent classes; p-values with 100,000 resamples | Table 1, III-D, IV-B to IV-E, S5.6 |
| 76 | CPU, cache | agreement of the second SR28 coding (rounds 1 to 4) with the released one; leads of Tables 4 and 7 recomputed with the coder's tables of rounds 1 and 4 | VII, S5.2 |
| 77 | CPU, cache | target with the estimator's error scaled; tolerance curves; four and then seven per-gram values of the weighed target replaced by SR28 entries; dishes with prepared salad left out; direct entries and random member choice in the category transfer; the per-pixel table calibrated as total energy over total pixels; the SR28 lead with five raw-matched classes matched to cooked entries | IV-C, S4.7, S6.14 |
| 78 | CPU, cache | the unweighted area error as comparator; lead by dish size (weighed energy, estimated energy, food area); error sizes in kilocalories; NutritionVerse-Real per-gram values; signed and unsigned, weighted and unweighted forms against W; zero crossing of the scaled lead over fwIoU with intervals; lead by test fold with a heterogeneity test and a random-effects summary; heterogeneity between quarters of estimated energy; ratio of the estimator's error to the segmentation change by network; ratio without plate siblings, network pairs of similar mIoU, Hartung–Knapp fold summary, sign-balanced lead by scale, fat share of unmasked energy; accurate pairs by food-only fwIoU | IV-B, IV-C, IV-D, V-C, S6.15 |

Criteria fixed before the corresponding results were seen are collected, with the recorded outcomes, in
`docs/criteria_fixed_in_advance.md`. Notebooks 49, 57, 66 and 68 also state their criteria in their
analysis cells.

A few values are carried between notebooks by hand rather than read from files: notebook 41 uses a value reported
by notebook 48; notebook 50 builds its post hoc family from leads reported by
earlier notebooks; notebooks 70 and 71 enter the raw p-values of the register-wide Holm adjustment from the
reports listed in `docs/criteria_fixed_in_advance.md`, and notebook 75 enters those of the FoodSeg103 and MyFoodRepo criteria in the same way. Notebook 75 recomputes the weighed-dish p-values from the counts
with 100,000 resamples. Notebook 05 reads the FoodSeg103 class names from a built-in list (its report says so); the
Hugging Face label list it can also load is not pinned.

## Where each table and figure of the article comes from

| Article | Notebook |
|---|---|
| Table 1 (evidence map, criteria numbered in the order written; full form in Table S4; register in `docs/criteria_fixed_in_advance.md`) | 45, 46, 49, 50, 51, 52, 55, 56, 57, 61, 62, 65, 66, 68, 69, 70, 71, 72, 75 |
| Table 4 (weighed dishes) | main rows: 61 (leads and intervals), 46 (fwIoU rates); checks: 55 and 71 (networks resampled), 61 (run 4, AbsAreaErr), 72 (10% of the dish), 62 (pairs at least 5 kcal apart; 72 and 77 give the same lead with other resampling streams), 75 (four runs pooled, dietary categories, oil, scaled estimator over fwIoU), 77 (seven per-gram values replaced, prepared salad left out, per-pixel table as total energy over total pixels; the four-value replacement, egg whites and bacon and the random matched class are in Section S6.14), 78 (quarters by estimated energy and food area, scaled estimator over AbsAreaErr, scale 0.95, the zero crossing over fwIoU, the three upper quarters with their heterogeneity, the lead by test fold), 70 (both signs of b weighted equally) |
| Table 5 (where the weighed-dish lead comes from) | 70 (sign of b, what dominates), 50 (size of difference), 72 (difference of at least 10% of the dish) |
| Table 6 (review in kilocalories) | 65, 67, 70 |
| Table 7 (per-image agreement with the tabulated target) | 45 (released models, ours), 29 and 46 (MyFoodRepo), 47 and 74 (Wasserstein Dice), 73 (fwIoU weighted by energy), 74 (Boundary IoU); five FoodSeg103 rows also by `tests/test_paper_values.py` |
| Table S5 (conditions on the knowledge) | 20, 29, 31, 33, 40, 42, 43, 45, 46, 51 |
| Fig. 1, Fig. 2, Fig. S2, Fig. S3 (choice of the images from the cache; values from the masks) | 64 |
| Fig. 3 (estimator's own error against the change caused by segmentation), Fig. S5 (mass against area) | 69 |
| Review curves of Section VI-B (tabulated target; Sections S6.2 and S6.5), Fig. S1 (weighed target) | 48 (curves), 51 (intervals), 52 (Fig. S1) |
| Table S75 (what carries the SR28 lead) | 65, 66, 67, 69 |
| Sections IV-C to IV-E and S6.13 (per-image mIoU variants, fwIoU weighted by energy, closeness of the predictions, heterogeneity, unmasked energy) | 73 |
| Sections V-A, V-C and S7.4 (boundary-aware aggregations, Wasserstein Dice with density background cost; Table S91) | 74 |
| Sections III-D, IV-B to IV-E and S5.6 (calibration scale, pooled runs, ratio of b to s, allocated unmasked energy, dietary categories, weak networks; Tables S36 to S40) | 75 |
| Fig. S4 (mass per pixel) | 28 |

## Reports

`reports/` holds the reports behind most quoted results, as written when each notebook was run (dates
in the `generated` line); paths of the data folder are shown as `<FOODSEG_DATA>`, and a few explanatory lines that
held no result were removed from the reports of notebooks 02 and 05 and from the code that prints them. The GPU notebooks 66 and
68 stopped in their analysis cell because a file was missing from their data folder (66: the SR28 table; 68: the counts
of notebook 49); their analysis cells
were then run on the saved counts by the scripts in `tools/` (reports ending in `_analysis`); the environment lines of
those reports describe the CPU session, and the checkpoint is not recorded in the counts (`ckpt : ?`). The analysis
cells of notebooks 32 and 34 also stopped after training and inference (32: the original table file was missing; 34:
the cached count files `old8_crop.npz` and `zoo11_cropfull.npz` were missing); their results were computed from the
cached counts by notebooks 45 and 46. Their criteria were first judged with the original table;
`report_45_foodseg103_results_from_cache_CPU_original_table.txt` (notebook 45 with
`FOODSEG_TABLE=energy_density_table.csv`) gives those values. `report_45_foodseg103_results_from_cache_CPU_sr28_cooked_table.txt` is notebook 45 with
`FOODSEG_TABLE=energy_density_table_sr28_cooked.csv`, the SR28 table with five usually cooked classes matched to cooked
entries (Supplementary Section S4.7). The report of the first run of notebook 30, on
which its criterion was judged, was not retained; its values are recorded in `docs/criteria_fixed_in_advance.md`, and
`reports/` holds the report of the second run, which the article analyzes. The released report of notebook 49 comes
from re-running its analysis on a CPU from the saved counts (`foodseg_on_n5k_counts.npz`) with 2,000 resamples; the A100
run used 300 resamples for coverage and gave the same verdicts (Supplementary Section S9, deviation iv).

Notebooks without a report here, and why: 36 is the inventory of the NutritionVerse-Real download, summarized in Supplementary Section S4.3; 07, 08, 10, 12, 14 to 16, 19, 20, 26 and 47 need the exported masks and
predictions (step 2), and 11, 17 and 27 compare density tables (11 and 27 download the Nutrition5k metadata; 17 reads the output of 11); their earlier reports were written under an earlier numbering with the original table and
are summarized in the Supplementary Material; the FoodSeg103 values that the article quotes with SR28 for these
sections are recomputed from the caches by notebooks 45 and 46, and the boundary-aware and Wasserstein Dice rows by
notebook 74, except the within-band shares of Section V-C and Section S7, whose SR28 values come from runs of notebooks 07, 11, 12, 14, 15, 16 and 20 whose reports are not released (the notebooks are); 06, 09, 13, 18 and 23 are GPU training or inference runs whose outputs enter the caches. The
FoodSeg103 Wasserstein Dice row of Table 7 (notebook 47) needs per-image confusion matrices, which are not in the
supplied cache, so it is outside the cache-based set; the report of notebook 74, which computes the same row from
the masks and predictions, reproduces it.

The first cell of each cache-based notebook lists the files it reads; the other notebooks name their inputs in `CFG`.

As the article's Acknowledgment states, an AI assistant (Claude, Anthropic) was used to write and debug the notebooks; the authors ran them and checked the reported numbers against the reports.

## Tools

| Script | Computes |
|---|---|
| `tools/weighed_lead_from_counts.py` | the first W row of Table 4 (dish per-gram EWAE against fwIoU, run 2) and the new-fold lead quoted under Table 1, from the weighed counts, with the set-up cells of notebook 78 |
| `tools/accurate_pairs_sr28.py` | inversion on comparisons in which both predictions are accurate, by per-image fwIoU, pixel accuracy or food-only fwIoU (Section S7) |
| `tools/bias_aware_reference.py` | the task-based change on the weighed dishes, with and without the median bias of the training dishes (Section S6.1) |
| `tools/depth_sensitivity.py` | notebook 57 recomputed from `depth_counts.npz`, with and without dishes of implausible depth (Section S5.1) |
| `tools/mfr_new_network_intervals.py` | intervals for the MyFoodRepo networks of notebooks 35 and 44 |
| `tools/mfr_sr28_mapping.py` | rebuilds `data/mfr_sr28_mapping.csv` from the SR28 files in `SR28_DIR` or from `data/sr28_energy.csv`; writes to the working directory unless given a path |
| `tools/signed_area_control.py` | controls of Section S8 from the cache |
| `tools/sr28_matching_worst_case.py` | worst-case SR28 matching of the twelve uncertain classes (Section S7.1) |
| `tools/composite_alternative.py` | inversion when one class takes another energy value, e.g., hanamaki baozi as a plain steamed bun (Table S84) |
| `tools/confirmatory_analysis_from_counts.py` | the analysis cell of notebook 66 on its saved counts (Section S5.2); `FOODSEG_OUT` sets the output folder |
| `tools/swin_l_analysis_from_counts.py` | the analysis cell of notebook 68 on its saved counts (Section S5.2) |
| `tools/nutrition5k_sr28_screen.py` | the per-gram value of every Nutrition5k ingredient against its SR28 entry; writes `nutrition5k_sr28_screen.csv` to `FOODSEG_OUT` (default: the working folder; Section S6.14) |
| `tools/second_coder_agreement.py`, `tools/second_coder_effect.py` | agreement of the second SR28 coding with the released one, and Tables 4 and 7 recomputed with it (Section S5.2) |

Each script states its inputs in its first lines and runs from any directory as
`FOODSEG_DATA=<data folder> python tools/<script>.py`, except three that take arguments:

```
FOODSEG_DATA=<data folder> python tools/composite_alternative.py 62 230
FOODSEG_DATA=<data folder> python tools/mfr_new_network_intervals.py mask2former_swin_b_mfr_counts.npz segformer_b5_mfr_counts.npz
python tools/second_coder_agreement.py data/sr28_second_coder_round4.csv - energy_density_table_coder2.csv
```

The last command is written for the repository folder; from elsewhere, give the path of the sheet.

## Second coder for the SR28 matching

`data/sr28_second_coder_sheet.csv` lists the 103 FoodSeg103 classes without the released matches (102 are matched; "other ingredients" takes the median). A second coder chose
one SR28 record per class by the rules of Section III-B of the article, without seeing the released matching.
`data/sr28_second_coder_round1.csv` is the blind first coding; rounds 2 to 4 are revisions of the entries that broke a
matching rule, after feedback that named the rule, never the released entry
(`data/sr28_second_coder_feedback_round1.csv` to `_round3.csv`; Section S5.2).
`python tools/second_coder_agreement.py <sheet.csv> [ABBREV.txt or -] [out.csv]` reports the agreement and writes a table in
the format of `energy_density_table_sr28.csv` to `out.csv` (default: the working directory; the released tables are `data/energy_density_table_coder2_round1.csv`: round 1; `data/energy_density_table_coder2.csv`: round 4); `tools/second_coder_effect.py` (table set by `CODER2_TABLE`; writes `second_coder_effect.csv` to the working directory)
and notebook 76 recompute the leads of Tables 4 and 7 with it.

## Fine-tuned weights

The weights of the sixteen baselines trained for the article are attached to the GitHub release of this repository:

| Release asset | Content | Written by |
|---|---|---|
| `foodseg103_baselines.zip` (SHA-256 `9cae825eaf24c374dddd8507d8b3554688f8cc63c0ff53e9d599b03eec2a3816`) | the eight FoodSeg103 baselines (Section V-B), one `<model>.pt` per network | 06, 09 |
| `myfoodrepo_baselines.zip` (SHA-256 `b4d6ed97c9b69fe4dcb6625c2463897a97b0ab37af711e75a24e3d9b441c63ee`) | the eight MyFoodRepo baselines (Section V-D), one `<model>.pt` per network | 23 |

Each file is a `torch.save` dictionary with the keys `model`, `state_dict` and `result` (the test-set mIoU recorded at
training, which matches Table S6 for FoodSeg103 and report 24 for MyFoodRepo); the five FoodSeg103 baselines of
notebook 09 also carry `cfg`, their training settings. Extract `foodseg103_baselines.zip` into
`<data folder>/baselines/`; notebook 49 loads them. The weights of the Nutrition5k and NutritionVerse-Real networks
are not released, nor are those of the SegFormer-B5, Mask2Former Swin-B and Swin-L fine-tunes of notebooks 32,
34, 35 and 44 (their counts are in `cache_area_counts.zip`, so the analyses run on a CPU, but
re-running notebook 68 needs notebook 34 on a GPU first); the weighed-dish per-image pixel counts are in `weighed_counts.zip`, and notebooks 30, 37, 53,
54, 57 and 66 retrain them.

## Using the measure

```python
import energy_eval as ee

table = ee.load_density_table()                                  # USDA SR28: 103 classes, kcal per 100 g, bands at k = 2, 3, 5
tp, gt_area, pred_area = ee.area_counts(gt_mask, pred_mask)       # label maps with values 0–103
score = ee.ewae(gt_area, pred_area, table.representatives(5))     # five-band EWAE; lower is better
target = ee.energy_error(gt_area, pred_area, table.density)       # the energy error of the mask
```

For arrays indexed `[image, model]`:

```python
rate, comparisons = ee.inversion_rate(score, target, higher_is_better=False)
coverage = ee.coverage_at(score, target, higher_is_better=False, budget=0.10)
```

`ee.load_density_table(ee.ORIGINAL_TABLE)` loads the original table. For another vocabulary,
`ee.quantile_bands(density, classes, k)` assigns k quantile bands and `ee.band_representatives(density, bands, k)`
gives the median density of each band.
`ee.nwae` is the same function as `ee.ewae` (the name used in the notebooks), and `ee.triage` is the article's
budget-limited review. In report 45, "k5 share of oracle" is a share of the oracle's coverage; the article's "57% of the
oracle's gain over random" is measured from the random baseline.

## Licenses

- **Code:** MIT License (`LICENSE`). The code imports, and does not redistribute, NumPy, pandas, SciPy, scikit-learn,
  PyTorch and torchvision (BSD licenses); OpenCV, Hugging Face `transformers` and `datasets`, `kaggle` and
  `kagglehub` (Apache 2.0); segmentation-models-pytorch (MIT); pycocotools (BSD-2-Clause); Pillow (MIT-CMU/HPND). Jupyter (BSD) and pytest (MIT) run the notebooks and the tests.
  Notebook 18 clones the FoodSeg103 benchmark code (Apache 2.0) with MMSegmentation and MMCV (Apache 2.0) at run
  time and writes a pure-PyTorch version of MMCV's criss-cross attention operator, with its Apache 2.0 attribution.
- **Data in `data/`, `docs/` and `reports/`:** CC BY 4.0 (`LICENSE-DATA`), except
  `data/nutritionverse_real/`, which is redistributed from NutritionVerse-Real under CC BY-NC-SA 4.0. The SR28
  values are works of the U.S. Government in the public domain.
- **Cached pixel counts:** see `LICENSE-DATA`. They hold per-image class areas, not images or masks; those derived
  from FoodSeg103 are under CC BY-NC 4.0, and those derived from NutritionVerse-Real are under CC BY-NC-SA 4.0, as
  the source dataset; the others are under CC BY 4.0.
- **Third-party code (NOTICE):** notebook 18 contains a pure-PyTorch port of the criss-cross attention operator
  of MMCV (Copyright OpenMMLab, Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0); that cell keeps the
  Apache 2.0 attribution, and the port is distributed under the Apache License 2.0 (full text in `LICENSE-APACHE-2.0`), not the MIT License.
- **Third-party datasets**, used under their own terms: FoodSeg103 (images from Recipe1M, non-commercial research;
  benchmark code Apache 2.0); Nutrition5k and the ingredient masks of Hand et al., CC BY 4.0; MyFoodRepo, CC BY 4.0;
  NutritionVerse-Real, CC BY-NC-SA 4.0.
- **Pre-trained and fine-tuned weights:** torchvision backbones (BSD-3-Clause); the MiT/SegFormer encoders and
  SegFormer checkpoints (NVIDIA Source Code License, non-commercial research and evaluation); the Mask2Former Swin
  checkpoints (as stated on their Hugging Face model cards); the eleven FoodSeg103 checkpoints (released by the
  FoodSeg103 authors with their benchmark code). The sixteen fine-tuned baselines are released for non-commercial
  research only, under the terms of their training data and pre-trained weights.

## Citation

```
@unpublished{phumeechanya2026foodseg,
  author = {Phumeechanya, Sopon and Sermwuthisarn, Parichat},
  title  = {Food Image Segmentation Metrics Track Dietary Energy Error Weakly When Estimator Error Dominates},
  note   = {Submitted to IEEE Access},
  year   = {2026}
}
```

Contact: Parichat Sermwuthisarn (sermwuthisarn_p@su.ac.th), Department of Electrical Engineering, Faculty of
Engineering and Industrial Technology, Silpakorn University, Nakhon Pathom 73000, Thailand.
