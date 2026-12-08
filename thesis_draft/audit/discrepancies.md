# Audit B — discrepancy and claims register

Every number in the report is either listed here as **confirmed** (with
the file/measurement that produced it) or avoided. "Overview" =
`PROJECT_OVERVIEW_SUMMER_2026.md`.

## Repository / framing

| claim (source) | verdict | evidence |
|---|---|---|
| Root repo has 7 commits, real history in nested repos | confirmed | git log |
| `OnePose` HEAD is `d9d5761` (20 Aug) | **stale** | HEAD is `5f0422a` (7 Dec 2026) |
| `src/` is ignored, new modules invisible | **stale** | fixed in `5f0422a`; modules tracked |
| `inference.py` and `inference_demo.py` are duplicates | **wrong** | demo uses `color_full` + `pred_vis`; inference uses `color`/`poses` + eval (`A7`) |
| DINOv2 `shuffle=True` bug | **fixed** | `dino_extractor.py:32` `shuffle=False`; `batch_size` passed |
| DINOv2 was part of the original plan | **wrong** | experimental replacement for missing poses; author statement |
| ArUco capture was part of the original plan | **wrong** | experimental replacement for iOS app after its servers went down; author statement |
| SAM3 masks exist for 10 images | **stale** | 858 masks in `coffee_mask-annotate/masks/`; only old 10 in `sam3/images/masks/` |
| `coffee_mask` = 10 frames, 45 pairs, 30 KB model | **stale** | 858 images, 4 331 pairs, 171 065 raw / 99 550 filtered points |
| `test_coffee`: 858 annotated frames, 426 test frames | confirmed | measured file counts |
| `test_coffee`: 425 `pred_vis` | confirmed | 425 files in `test_coffee-test/pred_vis/` |
| `my_object2` was never run through OnePose | **stale** | `data/demo/mug/` exists: annotation, SfM model, 126 `pred_vis` |
| `my_object2`: 759 samples / 881 frames, object is a mug | confirmed | measured; author statement |
| `my_object2` was not copied into `data/demo/` | **stale** | `data/demo/mug/mug-annotate`, `mug-test`, `sfm_model` exist |

## Mask pipeline

| claim | verdict | evidence |
|---|---|---|
| `colmap/tmp.ipynb` keeps points never inside a mask, while OnePose deletes them | **wrong** | both use the same rule: keep points seen inside at least once; delete points never inside |
| The mask filter deletes 0 points | **wrong** | computed on the already-filtered model; on the raw model 171 065 → 99 550, i.e. 71 515 deleted (41.8 %) |
| Masks are 0/255 and `==1` fails | **wrong for current data** | masks are 0/1 (`np.unique=[0,1]`) |
| Mask names require `<img>.png.png` | **fixed** | `run.py` uses `image.name.lower()`; masks are `<frame>.png` |
| Resolution mismatch between masks and reconstruction | **wrong for this branch** | both 1440×1920 |
| One empty mask exists | confirmed | `128.png`, 0.00 % area |
| Scale is metric in the mask branch | **wrong** | incremental SfM, no box/ArUco/pose use |
| Majority / all-observations rules were implemented | **wrong** | only computed over the raw model for sensitivity; code implements “at least once” only |
| Filter improves pose accuracy | **not demonstrated** | no annotations, no GT, no accuracy experiment |

## Environment / hardware

| claim | verdict | evidence |
|---|---|---|
| GTX 1660, i5-9300H | **stale** | author: GTX 1650 4 GB, 16 GB RAM |
| Python 3.12 port | confirmed | 3.12.13 |
| torch 2.13, torchvision 0.28, OpenCV 5.0, Wis3D 2.0.3 | confirmed | installed versions; lock file |
| `pycolmap` undeclared | confirmed | absent from `pyproject.toml` and lock; env has 4.1.1 |
| `opencv-python` vs `-headless` inconsistency | confirmed | `pyproject.toml` says `opencv-python`, env has only headless |
| Calibration resolution ≠ video resolution | **wrong** | both 3840×2160 |
| Calibration used 10 images | **stale** | 8 JPGs |

## Results

| claim | verdict | evidence |
|---|---|---|
| Official CMD 0.8399 / 0.9484 / 0.9644 | confirmed | `runs/eval/test_sample/...matchafranzzi-4.txt`; 562 frames |
| `test_coffee` evaluation is `nan` | confirmed | eval file |
| Cause of `nan` is missing GT / PnP / scale | **wrong** | test sequence has 0 `color/`, 0 `poses/`, 0 `intrin_ba/`; evaluation loop is empty (`A7`) |
| `coffee_mask` raw reconstruction | confirmed | 858 images, 171 065 points, 1 408 164 observations |
| Mask branch produces no `anno/` | confirmed | `run.py:215-223` |
| XFeat was integrated | **wrong / not done** | no `xfeat` string anywhere in the repos (`A8`) |
| SAM3 “fully replaces ARKit” | **not supported** | masks replace box-based point filtering only; poses and metric scale still need ArUco/poses; annotations missing |

## Measured numbers used in the text

All from `thesis_draft/tables/measurements.json` (produced by
`thesis_draft/scripts/measure.py` on 2026-12-08):

- pairs: 858-image exhaustive 367 653, DINOv2 4 331 (1.18 %), median gap
  4, 77.4 % gaps ≤15; 172-image subset exhaustive 14 706, co-visibility
  860 (5.85 %).
- reconstruction raw: 858 images/cameras, 171 065 points, 1 408 164
  observations, mean track 8.23, median 4, max 444, 6 524 points with
  track 2, mean 1 641.2 observations per image.
- reconstruction filtered: 99 550 points, 824 678 observations, mean
  track 8.28, median 4, max 437, 4 639 points with track 2, mean 961.2
  observations per image.
- cameras: 858, one per image, `SIMPLE_RADIAL` 1440×1920; median
  f=1552.8 px (range 1520.3–1608.8), median k=0.0059.
- masks: 858 files, mean area 9.90 %, median 10.11 %, min 0.00 %
  (`128.png`), max 16.25 % (`857.png`).
- mask scores on raw model: ever inside 99 550; majority 94 982; all
  80 074; deleted 71 515 / 76 083 / 90 991.
- collector: 881 frames, 3840×2160, 23.99 fps, 759 samples; Frames and
  ARposes 881 lines.
- environment versions as in A1.

## Units of the custom collector

| claim | verdict | evidence |
|---|---|---|
| Collector outputs use the same units as official OnePose | **wrong** | `my_object2/Box.txt` extents 200 (mm), poses ~10³; official data ~0.1–0.3 (m) |
| Integrating `my_object2` without unit conversion is ready for CMD | **not demonstrated** | PnP `scale=1000` and CMD `*100` assume metres; mm data would give CMD 10× larger |

## Custom object `mug` / `my_object2`

| claim | verdict | evidence |
|---|---|---|
| Annotated sequence has 759 usable frames, test sequence 126 frames | confirmed | file counts `mug-annotate/color`, `mug-test/color_full` |
| Known-pose SfM used 152 of 759 annotated frames | confirmed | `sfm_empty`/`sfm_ws/model` contain frames 0,5,10,…,755; config `down_ratio: 5` (not a detection failure) |
| SfM model before box/track filtering | confirmed | 1 102 3D points (`pycolmap` on `sfm_ws/model`) |
| Annotations after filtering | confirmed | 112 keypoints3d in `anno_3d_collect.npz` |
| Test inference produced 126 `pred_vis` | confirmed | file count in `mug-test/pred_vis` |
| Test sequence has reference poses | **wrong** | `mug-test` has no `poses/`; `Frames.txt` borrowed from annotated (author statement) |
| Pilot CMD on annotated sequence 0.0277 / 0.1120 / 0.1765 | confirmed (pilot, not used in text) | `inference.py` on 759 frames, 2026-12-08, mm→m conversion; 152 frames were in the SfM, so this is not a clean benchmark |
| `mug-test` `Frames.txt` is a valid test metadata | **wrong** | copied from `mug-annotate` only to smoke-test the pipeline (author statement) |

## Implementation / future work

| claim | verdict | evidence |
|---|---|---|
| DeepLM fork was altered for modern PyTorch/CUDA | confirmed | `git diff a5536cb..HEAD` in `DeepLM/`: CMake ≥3.15, C++17, `data_ptr<T>()`, `torch_python`, scikit-build-core, RPATH |
| DeepLM is needed only by the tracking module | confirmed | `src/tracker/ba_tracker.py:4` imports `DeepLM.TorchLM.solver` |
| Mask-branch SfM uses SIFT | confirmed | `pycolmap.extract_features` / `match_image_pairs` defaults in `colmap_reconstruction.py` |
| XFeat can directly replace SuperPoint without retraining GAT | **wrong** | GATsSPG trained on 256-d SuperPoint descriptors; XFeat gives 64-d descriptors (author statement) |
| XFeat retraining requires rebuilding SfM models for all training objects | confirmed (author statement) | no XFeat code in repo; retraining pipeline not built |
| Cheap pair-selection baseline is a fixed 10–15 frame window | author statement | replaces the earlier 5–10 note |
| 2D–3D matching is the open blocker; three options considered | author statement | mask SfM reaches filtered model; no `anno/` or inference path |
