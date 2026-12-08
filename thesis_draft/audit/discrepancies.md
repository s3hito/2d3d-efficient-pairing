# Audit B — discrepancy and claims register

Every number that appears in the thesis draft is either listed here as
**confirmed** (with the file/measurement that produced it) or marked `\todo` in
the text. "Overview" = `PROJECT_OVERVIEW_SUMMER_2026.md`.

## Repository / timeline

| claim (source) | verdict | evidence |
|---|---|---|
| Root repo has 7 commits, real history in nested repos | confirmed | `git log` root: 7 commits (12 May, 15 Jul); nested repos have their own logs |
| The overview timeline is not chronological | confirmed | overview lists 9 Aug after 17 Aug; git dates are monotonic per repo |
| `OnePose` HEAD is `d9d5761` (20 Aug) | **stale** | HEAD is `5f0422a` (7 Dec 2026) |
| `src/` is ignored, new modules invisible | **stale** | `src/` removed from `.gitignore` in `5f0422a`; three modules are tracked |
| `inference.py` and `inference_demo.py` are duplicates | **wrong** | demo uses `color_full` + `pred_vis`, inference uses `color`/`poses` + eval (`A7`) |
| `DINOv2` `shuffle=True` bug | **fixed** | `dino_extractor.py:32` `shuffle=False`; `batch_size` is passed (16) |
| `batch_size` accepted but ignored | **stale** | `extract_embeddings` uses the argument (line 32) |
| SAM3 masks exist for 10 images | **stale** | `OnePose/.../masks/` has 858; `sam3/images/masks/` still has the old 10 (`A4`) |
| `coffee_mask` = 10 frames, 45 pairs, 30 KB model | **stale** | 858 images, 4 331 pairs, 99 550 points, 789 MB DB (`A6`) |
| `coffee_mask` has no poses/intrin/Frames/Box | confirmed | `ls coffee_mask-annotate` → only `color/`, `masks/` |
| `test_coffee`: 858 annotated frames, 426 test frames | confirmed | measured file counts |
| `test_coffee`: 425 `pred_vis` | confirmed | 425 files in `test_coffee-test/pred_vis/` |
| `my_object2` was never run through OnePose | **disputed** | author says it was run after August, results unstable; no artefact in repo → `\todo` |
| `my_object2`: 759 samples / 881 frames | confirmed | measured |
| `my_object2` was not copied into `data/demo/` | confirmed | only `coffee_mask`, `test_coffee` exist |

## Mask pipeline

| claim | verdict | evidence |
|---|---|---|
| `colmap/tmp.ipynb` keeps points never inside a mask, while OnePose deletes them | **wrong** | both use the same rule: delete points never inside, i.e. keep points seen inside at least once (`A6`) |
| The mask filter works as intended (removes background) | **not demonstrated** | all 99 550 points are inside ≥1 mask; filter deletes 0 points (`A6`) |
| Masks are 0/255 and `==1` fails | **wrong for current data** | masks are 0/1 (`np.unique=[0,1]`) |
| Mask names require `<img>.png.png` | **fixed** | `run.py` uses `image.name.lower()`; masks are `<frame>.png` |
| Resolution mismatch between masks and reconstruction | **wrong for this branch** | both 1440×1920 full frames |
| One empty mask exists | confirmed | `128.png`, 0.00 % area |
| Scale is metric in the mask branch | **wrong** | incremental SfM, no box/ArUco/pose use (`A6`) |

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
| Official CMD 0.8399 / 0.9484 / 0.9644 | confirmed | `runs/eval/test_sample/0501-matchafranzzi-boxmatchafranzzi-4.txt`; 562 frames |
| `test_coffee` evaluation is `nan` | confirmed | eval file |
| Cause of `nan` is missing GT / PnP / scale | **wrong** | test sequence has 0 `color/`, 0 `poses/`, 0 `intrin_ba/`; evaluation loop is empty (`A7`) |
| Mask branch produces no `anno/` | confirmed | `run.py:215-223` |
| XFeat was integrated | **wrong / not done** | no `xfeat` string anywhere in the repos (`A8`) |
| SAM3 "fully replaces ARKit" | **not supported** | masks replace box-based point filtering only; data capture and SfM scale still need ArUco/poses; annotation step missing |
| Applying masks after reconstruction gives the same accuracy as before | **unverified** | no accuracy experiment; on coffee the filter removes 0 points |

## Measured numbers used in the text

All from `thesis_draft/tables/measurements.json` (produced by
`thesis_draft/scripts/measure.py` on 2026-12-07):

- pairs: 172-image subset exhaustive 14 706, co-visibility 860; 858-image
  exhaustive 367 653, DINOv2 4 331 (1.18 %), median gap 4, 62.9 % gaps ≤5,
  77.4 % ≤15.
- reconstruction: 858 images/cameras, 99 550 points, 824 678 observations,
  mean track 8.28, median 4, max 437, 4 639 points with track length 2,
  mean observations per image 961.2, 858 cameras (one per image), median
  f=1552.8 px (range 1520.3–1608.8), median k=0.0059.
- masks: 858 files, mean area 9.90 %, median 10.11 %, min 0.00 % (`128.png`),
  max 16.25 % (`857.png`).
- mask scores: ever inside 99 550; majority 94 982; all 80 074; delete 0.
- collector: 881 frames, 3840×2160, 23.99 fps, 759 samples; Frames/ARposes 881 lines.
- timings (2026-11-04, test_coffee, 172 images, 860 pairs): SuperPoint export
  5 s, SuperGlue matching 63 s; no DINOv2/pycolmap timing logged.
- environment versions as in A1.

## Jednotky vlastného zberača

| claim | verdict | evidence |
|---|---|---|
| Zberač vytvára polohy a box v rovnakých jednotkách ako oficiálne OnePose dáta | **wrong** | `my_object2/Box.txt` má extents 200 (mm), translácie v `poses_ba/0.txt` sú rádovo 10^3; oficiálne `test_coffee` má extents ~0.1 a translácie ~0.3 (m). `parse_scanned_data.py` nič nekonvertuje. |
| Integrácia `my_object2` bez konverzie jednotiek je priamo použiteľná na CMD | **not demonstrated** | PnP a box filter sú vnútorne konzistentné, ale `ransac_PnP(scale=1000)` a CMD (`*100`) predpokladajú metre. Pri mm dátach by CMD bolo 10x väčšie. Netýka sa to inferencie bez GT, ale týka sa budúceho vyhodnotenia. |
