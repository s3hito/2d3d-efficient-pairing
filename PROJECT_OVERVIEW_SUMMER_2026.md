# Project Context — Summer 2026 (May–August)

**Project:** `2d3d-efficient-pairing` — diploma project built around **OnePose** (one-shot 2D–3D object pose estimation without CAD models).

**Last relevant work:** 20 August 2026. Nothing has been committed since. This document reconstructs what was done, what works, what is half-finished, and where to resume. The document may reference a little outdated information about dataloader's shuffle set to True and segmentation masks were generated for 10 images. In reality those issues have been fixed. The dataloader value is set to False and segmentation masks have been generated for all 858 images.

---

## 1. 30-second summary

- `OnePose/` is the main working copy and contains almost all of the real work.
- The original OnePose demo pipeline was ported to **Python 3.12 / modern PyTorch / CUDA 13**, made runnable, and verified on the official sample object.
- A **custom dataset collector** (`OnePoseDatasetCollector/`) was built around an ArUco board so new objects can be captured without the OnePose iOS app.
- The last research direction (18–20 August) was making pairing/SfM more efficient and object-centric:
  - **DINOv2 global embeddings** to choose image pairs instead of pose-based co-visibility.
  - **SAM3 segmentation masks** to remove background 3D points instead of relying only on a 3D bounding box.
  - **pycolmap incremental reconstruction** from the selected pairs, instead of triangulating with known ARKit poses.
- The normal pipeline works on the official `test_sample` object (CMD 0.84 / 0.95 / 0.96). The custom `test_coffee` inference ran, but its last evaluation produced `nan`.
- The mask-based branch is **not end-to-end yet**: it produces a filtered sparse reconstruction, but no SuperPoint feature file / `anno` files for inference or 2D–3D pairing.

---

## 2. Repository map and Git structure

| Path | What it is | Git state |
|---|---|---|
| `OnePose/` | Main working copy of OnePose. Almost all code changes are here. | Its own Git repo, branch `main` at `d9d5761` (20 Aug 2026), 22 commits ahead of the pointer stored in the root repo. `release/making-it-work` was merged into `main`. |
| `sam3/` | Clone of Meta's SAM3, used to generate object masks. | Own Git repo, branch `main`, one local commit `fbe9753` ("first changes") ahead of `origin/main`. Very large uncommitted working tree (see §7). |
| `OnePoseDatasetCollector/` | Custom ArUco-board data collector for OnePose; based on a 2023 third-party repo. | Own Git repo, **untracked by the root repo**, with uncommitted changes. |
| `colmap/` | Only `tmp.ipynb` and IDE files. A prototype for filtering COLMAP 3D points with SAM3 masks. | Part of root repo. Notebook modified after its commit (only output metadata). |
| `README.md` (root) | Just `# 2d3d-efficient-pairing`. | Root repo. |
| `_inspect_notebooks.py` | Small helper that dumps code cells/outputs from `.ipynb` files. | Untracked in root. |
| `tmp_onepose/` | Old full copy of OnePose; deleted on 15 July. | Only in old root commits. |

### Important Git facts

- The root repository has only **7 commits** (12 May and 15 July 2026). The summer work is inside the nested repositories, not in the root history.
- `OnePose` and `sam3` are stored as **gitlinks** (`160000` entries), but there is **no `.gitmodules`**. A fresh clone of the root will therefore not know how to restore them.
- The root still points `OnePose` at commit `3429416` (15 July), while the actual `OnePose` checkout is at `d9d5761` (20 August). Root `git status` shows `M OnePose` for this reason.
- `OnePose/.gitignore` ignores `src/`, `data/`, `dinov2/`, `temp.py`, `temp.ipynb`, `notes.txt`, `runs/`, `track_kpt.mp4`, `*.log`, etc.
  - Existing tracked files under `src/` still show modifications, but **new source files are invisible to `git status`**. The new mask/DINOv2 modules are in this category:
    - `src/sfm/colmap_reconstruction.py`
    - `src/sfm/dino_extractor.py`
    - `src/sfm/transforms.py`
- `OnePose` has only small uncommitted changes: one removed debug comment in `inference_demo.py`, plus file-mode changes (`100755 → 100644`) on scripts caused by copying between Windows/WSL.
- `sam3` and `OnePoseDatasetCollector` have substantial uncommitted work.

---

## 3. Timeline

### 12 May 2026 — root project created
- Root commits `43ac94e`, `02702d0`, `cc242b0`.
- A complete `onepose/` copy, `colmap/tmp.ipynb`, and a `sam3` gitlink were added.
- `colmap/tmp.ipynb` is the first prototype of the mask idea: load a COLMAP reconstruction of a `building` dataset, project 3D points into SAM3 masks, delete points that fall outside the mask, write the filtered reconstruction. This exact helper was later ported into `OnePose/run.py`.

### 15 July 2026 — repository cleanup and Python 3.12 port
- Root commit `6c1e6f9` deleted the old `tmp_onepose/` copy; `OnePose` became a proper nested repository.
- Root commits `d2a1d9a`, `b23bb39`, `d70d2da` are essentially "initial commit / not functioning" snapshots.
- In `OnePose`:
  - `cffe7e8` — initial import, "not functioning".
  - `3429416` — `.gitignore`.
  - `c492c79` — **Python 3.12 port**: `environment.yaml`/`requirements.txt` replaced by `pyproject.toml`, model `pip install -e .`, egg-info generated.
- In `sam3`: local commit `fbe9753` added a test image and a snapshot of some April image data/notebooks. No SAM3 source changes (only formatting/line endings).

### 20–21 July 2026 — getting the pipeline to run
Commits in `OnePose`: `db0e5b2`, `1da8580`, `36a3b74`, `b367c12`, `84bde1d`, `b04e72a`, `020d7a1`, `d871429`, `16e6a64`, `3f1863d`.

- Dependencies installed and pinned (`requirements_locked.txt`).
- Weights placed under `data/models/`:
  - `GATsSPG.ckpt`
  - `superpoint_v1.pth`
  - `superglue_outdoor.pth`
- Fixes:
  - `vis_utils.py`: `cm.get_cmap("jet")` → `matplotlib.colormaps["jet"]`.
  - `src/utils/colmap/database.py`: deprecated `ndarray.tostring()` → `tobytes()`.
  - `SuperPoint`: `grid_sample` always uses `align_corners=True`.
  - `inference.py` / `inference_demo.py`: checkpoint loading with `map_location="cuda:0"` and later `weights_only=False`.
  - `filter_points.merge`: temporary handling of empty `points_idxs`; later removed and replaced by `redo: True`.
  - Qt crash worked around with `QT_QPA_PLATFORM=offscreen`, then by installing **`opencv-python-headless`**.
  - Wis3D installed from GitHub (newer than the wheel in the README).
- **Milestone:** `feature_matching_object_detector.py` and `inference.py` were both run successfully.

### 23 July 2026 — inference/script cleanup
Commits `0d8e274`, `c31b0bb`.
- `map_location` and `weights_only=False` added to `inference_demo.py`.
- New helper scripts: `scripts/inference_solo.sh`, `scripts/preprocess+sfm.sh`, `scripts/sfm_solo.sh`.
- Written note in scripts: `inference_demo.py` looks abandoned; `inference.py` + separate `feature_matching_object_detector.py` is cleaner; consider dropping `inference_demo.py` later.
- `OnePose/notes.txt` records the important warning: the last part of the demo pipeline assumes the object is always visible; if it is absent/blurred, `inliers` may be an empty Python list and the code fails around line 265 of `inference_demo.py`.

### 8 August 2026 — preprocessing / symlink issue
Commit `bc3939e`.
- `parse_scanned_data.py` was generating `intrin_ba`/`poses_ba` symlinks for the demo data. SfM failed with the existing `_ba` folders.
- Workaround: keep the `_ba` folders, add `_ba` names, add a dedicated `sfm_spp_spg_test_coffee.yaml`, add `scripts/sfm_solo.sh`.
- Commit message explicitly says this was still an unresolved structural issue.

### 17 August 2026 — file-structure overhaul
Commits `19e9349`, `0c29d96`, `73bb3c1`, `57e8304`, `f75af58`, merge `e21d1a1`, `e4667ad`.

- `parse_scanned_data.py` switched from `argparse --scanned_object_path` to **Hydra config** (`cfg.dataset.data_dir`).
- SfM output moved from `data/sfm_model/<object>` to the object folder: `data/demo/<object>/sfm_model`.
- `dataset.outputs_dir` no longer uses a `{}` format placeholder.
- **Removed the `poses_ba` / `intrin_ba` symlink workaround entirely.**
  - `src/utils/path_utils.py` now reads `poses/` and `intrin/` (not `poses_ba/`, `intrin_ba/`).
  - The pipeline now works with the folders directly produced by `parse_scanned_data.py`.
- Added `configs/experiment/custom_object.yaml` and `configs/preprocess/sfm_spp_spg_custom_object.yaml` for custom objects.
- README commands simplified (object-detect mode now set in config).
- `e4667ad` cleaned **merge-conflict markers** out of `requirements_locked.txt` after merging `release/making-it-work`.

### 9 August 2026 — custom dataset collector (separate repo)
Work in `OnePoseDatasetCollector/`:
- Camera calibration with a 5×5 chessboard (`calib/calib.py`, 10 JPGs, 3840×2160).
- `calib/intrin.txt` and `configs/intrin/intrin.txt`: fx ≈ 4770.23, fy ≈ 4880.25, cx ≈ 2053.27, cy ≈ 1093.34.
- `detect_arucoboard_video.py` added: video-file support, frame stepping, headless `--auto` mode, and export of ARKit-style `Frames.txt` / `ARposes.txt` / `Box.txt` / `Frames.m4v`.
- Generated `out/datasets/my_object2/`: **759 saved 512×512 samples** out of an 881-frame video, plus raw ARKit-style files. Box is a 200×200×200 mm cube.
- This dataset has **not yet been copied into `OnePose/data/demo/`** or run through OnePose.

### 18–20 August 2026 — SAM3 masks + DINOv2 + pycolmap (last research push)
In `sam3/`:
- `auth.ipynb` modified to run the SAM3 image model on GPU with text prompt **"coffee jar"** over 859 extracted RGB frames.
- Only **10 masks** were produced before stopping: frames `117, 164, 38, 58, 637, 744, 748, 828, 850, 852`.
- `tmp.ipynb` transposes/visualises the masks (`mask.T`) and checks 0/1 pixel values.
- The 10 masks and matching full-resolution RGB frames were copied into OnePose as `data/demo/coffee_mask/`.

In `OnePose/`:
- `d9d5761` — **"Added the ability to use segmentation masks to create sfm"**.
  - `configs/config.yaml`: new `sfm.use_sam3_masks` flag.
  - `configs/preprocess/sfm_spp_spg_custom_object.yaml`: `obj_name: coffee_mask`, `use_sam3_masks: True`, `down_ratio: 1`.
  - `run.py`: branches SfM/postprocess on the mask flag; adds `get_ponits_ids_outside_mask`.
  - `src/sfm/pairs_from_poses.py`: when masks are enabled, pairs come from **DINOv2 embedding retrieval** (`pairs_from_retrieval`) instead of pose co-visibility.
  - New untracked modules: `src/sfm/colmap_reconstruction.py`, `src/sfm/dino_extractor.py`, `src/sfm/transforms.py`.
  - `dinov2/` clone added (ignored by Git).
- `run.log` shows repeated DINOv2 embedding extraction on 18–20 August, ending at 20 August 19:02.
- `coffee_mask` result: 10 full-resolution 1440×1920 images, 10 masks, 45 pairs (all 10-choose-2), a pycolmap database and sparse model `sfm_model/0` (`points3D.bin` ≈ 30 KB — a small reconstruction).
- No further commits after `d9d5761`.

---

## 4. How the pipeline works (needed to understand the changes)

### Original OnePose flow

1. **Capture / parse**
   - ARKit-style input: `Frames.m4v`, `ARposes.txt`, `Box.txt`, `Frames.txt`.
   - `parse_scanned_data.py` creates `color/`, `poses/`, `intrin/`, `M/`, `bbox/`, `reproj_box/`, `intrinsics.txt`, and `box3d_corners.txt`.
   - Annotated frames are cropped around the projected 3D box and resized to 512×512.

2. **SfM with known camera poses**
   - `src/sfm/extract_features.py` — SuperPoint features.
   - `src/sfm/pairs_from_poses.py` — co-visibility pairs from known poses.
   - `src/sfm/match_features.py` — SuperGlue matching.
   - `src/sfm/generate_empty.py` — empty COLMAP model containing the known camera poses.
   - `src/sfm/triangulation.py` — COLMAP point triangulation.

3. **Postprocess into 2D–3D training/pairing data**
   - `filter_tkl.py` — track-length filtering.
   - `filter_points.py` — 3D bounding-box filtering + merge nearby points.
   - `feature_process.py` — average descriptors and save:
     - `anno_2d.json`
     - `anno_3d_average.npz`
     - `anno_3d_collect.npz`
     - `idxs.npy`

4. **Inference**
   - `feature_matching_object_detector.py` optionally finds the object in query images by 2D matching.
   - `inference.py` / `inference_demo.py` extracts SuperPoint keypoints on the query, matches 2D–3D with GATs+SuperGlue, runs RANSAC PnP, optionally tracks.
   - `src/evaluators/cmd_evaluator.py` computes CMD 1/3/5 cm + degree metrics.

### How the summer work maps onto this

| Goal | Old approach | New approach in this repo |
|---|---|---|
| Get custom data | OnePose iOS app / ARKit | ArUco-board video collector (`OnePoseDatasetCollector`) |
| Choose image pairs | Known poses + co-visibility | DINOv2 global embeddings + top-k retrieval |
| Restrict 3D points to object | 3D bounding box | SAM3 segmentation masks |
| SfM camera poses | Known ARKit poses + triangulation | pycolmap incremental mapping (mask branch) |

This is the "efficient 2D–3D pairing" direction: avoid expensive all-pairs matching and avoid background points.

---

## 5. What exists now — folder by folder

### 5.1 `OnePose/` — environment and packaging

- `pyproject.toml` — Python 3.12 port; PyTorch intentionally installed separately; `project.name = "onepose"`.
- `requirements_locked.txt` — full pinned env, including torch 2.13, torchvision 0.28, OpenCV headless 5.0, Wis3D 2.0.3.
  - It still contains an editable install pinned to `github.com/s3hito/OnePose@d871429` (an older commit). Reinstalling from this file can silently downgrade the code.
- `src/onepose.egg-info/top_level.txt` maps top-level packages (`sfm`, `models`, `utils`, …) to `src/`, which is why imports like `from sfm.transforms import ...` can work in the editable install.

**Known dependency inconsistencies**
- `pyproject.toml` lists `opencv-python`, while the working environment uses `opencv-python-headless` (the Qt workaround).
- `pycolmap` is used by the new mask branch but is **not declared** in either `pyproject.toml` or `requirements_locked.txt`.
- DINOv2 is loaded via `torch.hub`; `dinov2/` contains a clone but the code does not point `torch.hub` at it explicitly.

### 5.2 `OnePose/` — preprocessing

- `parse_scanned_data.py` is now a Hydra entry point:
  - reads `cfg.dataset.data_dir`
  - processes `*-annotate` and `*-test` folders
  - creates `poses/`, `intrin/`, `M/`, `bbox/`, `reproj_box/`, `color/`, `color_full/`
  - no longer creates `poses_ba`/`intrin_ba` symlinks.
- `src/utils/path_utils.py` was updated to look in `poses/` and `intrin/`.
- `test_coffee` is fully parsed:
  - 858 annotated frames
  - 858 `color/` 512×512 crops and `color_full/`
  - 858 `poses/` + `intrin/`
  - 426 test full frames, 425 `pred_vis` outputs.
- `coffee_mask` is only a mask experiment:
  - 10 full-resolution 1440×1920 images
  - 10 masks named `*.png.png`
  - no `poses/`, `intrin/`, `Frames.txt`, `ARposes.txt`, or `Box.txt`.

### 5.3 `OnePose/` — normal SfM result on `test_coffee`

`data/demo/test_coffee/sfm_model/outputs_superpoint_superglue/` contains:

- `feats-superpoint.h5` (≈103 MB)
- `matches-superglue.h5` (≈4.8 MB)
- `pairs-covis10.txt`
- `sfm_empty/`, `sfm_ws/model`, `tkl_model/`
- `anno/anno_2d.json`, `anno_3d_average.npz` (≈3 MB), `anno_3d_collect.npz` (≈26 MB), `idxs.npy`
- `model.ply` (≈119 KB)

So the **normal known-pose SuperPoint/SuperGlue pipeline completed on `test_coffee`**, and produced inference-ready annotation files.

### 5.4 `OnePose/` — mask-based SfM (unfinished)

New flow when `sfm.use_sam3_masks: True`:

1. `pairs_from_poses.covis_from_pose()` detects the flag and calls `pairs_from_retrieval()`.
2. `pairs_from_retrieval()`:
   - `dino_extractor.extract_embeddings(img_lists, batch_size=16)`
   - L2-normalises embeddings
   - cosine similarity matrix (`torch.mm`)
   - selects top-k neighbours per image, writes basenames to `pairs.txt`.
3. `colmap_reconstruction.reconstruct(cfg)`:
   - creates `database.db`
   - `pycolmap.extract_features`
   - imports pairs
   - `pycolmap.match_image_pairs`
   - `pycolmap.incremental_mapping`
   - writes reconstruction to `sfm_model/0`.
4. `run.py::postprocess()` mask branch:
   - reads `sfm_model/0`
   - for every 2D observation, checks the corresponding mask pixel
   - counts how many times each 3D point lands inside the mask
   - deletes points that were **never** inside the mask
   - writes the filtered reconstruction back to `sfm_model/0`.

`coffee_mask` state:
- 10 frames, 45 pairs (all combinations).
- `sfm_model/database.db` (≈9 MB), `pairs.txt`, `sfm_model/0/` (`points3D.bin` ≈30 KB).
- The mask branch does **not** create `feats-superpoint.h5` or `anno/*.npz` / `anno_2d.json`.
- Therefore this reconstruction is **not yet usable by `inference.py`** or by the 2D–3D pairing step.

### 5.5 `OnePose/` — DINOv2 retrieval

Files:
- `src/sfm/dino_extractor.py` — `ImagePathDataset`, `extract_embeddings`, model `dinov2_vitb14_reg`, `forward_features()["x_norm_clstoken"]`.
- `src/sfm/transforms.py` — DINOv2/ImageNet eval transform (resize 256, center crop 224, normalize).
- `dinov2/` — a clone of the DINOv2 repository (ignored by OnePose Git).

**Critical bug:** `DataLoader(..., shuffle=True)` in `dino_extractor.py`. The embedding rows are therefore in a random order, but `pairs_from_retrieval` indexes them as if they matched `img_lists`. The resulting pairs are effectively random. This should be `shuffle=False`. Note: Fixed

Minor issues:
- `batch_size` argument is accepted but ignored (hard-coded 32).
- `extract_embeddings` returns a CUDA tensor; similarity computation then moves to CPU, fine but memory-heavy.
- `torch.hub.load('facebookresearch/dinov2', ...)` may use the default torch hub cache rather than the local `dinov2/` clone. First run needs internet/model download.

### 5.6 `OnePose/` — inference and results

- `inference.py` is the cleaner path: separate `feature_matching_object_detector.py` + `inference.py`.
- `inference_demo.py` is the older demo path with its own 2D detection and tracking; it duplicates much of `inference.py`.
- `configs/experiment/test_coffee.yaml` runs the custom coffee demo:
  - `scan_data_dir: ${data_dir}/demo`
  - `sfm_model_dir: ${data_dir}/demo/test_coffee/sfm_model`
  - `GT_present: False`, `use_tracking: True`, `save_wis3d: True`.
- `configs/experiment/custom_object.yaml` is a generic template but still has `obj_name: test_mug`; it must be changed for a new object.

Observed results:
- Official sample (`0501-matchafranzzi-box`):
  - `cmd1: 0.8398576512455516`
  - `cmd3: 0.9483985765124555`
  - `cmd5: 0.9644128113879004`
  - This is a healthy result and shows the normal pipeline works.
- `test_coffee`:
  - 425 of 426 test frames produced `pred_vis`.
  - `runs/eval/test_sample/sfm_modeltest_coffee-test.txt` contains:
    ```
    cmd1: nan
    cmd3: nan
    cmd5: nan
    ```
  - So inference ran, but evaluation is not meaningful yet. Likely causes: missing/invalid GT poses for some frames, no valid PnP poses, or scale mismatch.
- `track_kpt.mp4` exists (≈13 MB), presumably a demo tracking output.

### 5.7 `sam3/` — mask generation

- Local commit `fbe9753` ("first changes") adds `test_img.jpg` and an April dataset snapshot; source code differences are only formatting/line endings.
- Current working tree (uncommitted) contains:
  - `auth.ipynb` modified: SAM3 image model on GPU, bfloat16 autocast, text prompt **"coffee jar"**, loops over `images/rgb/*`.
  - `images/rgb/0.png … 858.png` (859 full-resolution frames extracted from the `test_coffee` video).
  - `images/masks/` only 10 masks (`117.png.png`, `164.png.png`, `38.png.png`, `58.png.png`, `637.png.png`, `744.png.png`, `748.png.png`, `828.png.png`, `850.png.png`, `852.png.png`).
  - `images/masks/` and `images/rgb/` old April files are deleted in the working tree.
  - `videos/test_coffee.mp4` (≈50 MB).
  - `auth.md`, modified example notebooks.
- `tmp.ipynb` transposes masks (`mask.T`) and visualises them; the masks are binary 0/1.
- The 10 masks and matching full-resolution RGB frames were copied to `OnePose/data/demo/coffee_mask/`.
- `coffee_mask` image/mask pairs are byte-identical to the corresponding `sam3/images/...` files.

### 5.8 `OnePoseDatasetCollector/` — custom capture

Based on `siatheindochinese/OnePoseDatasetCollector`; uses a diamond-shaped ArUco board.

Work done:
- Camera calibration:
  - `calib/calib.py` — 5×5 chessboard, 10 images, `cv2.calibrateCamera`, writes `calib/intrin.txt`.
  - Calibration images are 3840×2160.
  - Matrix copied to `configs/intrin/intrin.txt`.
- `detect_arucoboard_video.py` (new, untracked):
  - consumes a video **file**, not only a live `cv2.VideoCapture` stream
  - `n`/`p` frame step, `[`/`]` jump 15 frames, space saves + advances
  - `--auto` headless mode: scans the whole video, saves every frame where ArUco detection + `solvePnP` succeed, no GUI
  - fixes found in the original:
    - `--intrin` was parsed but ignored (always loaded `intrin_ps3.txt`)
    - `reproj_box` output folder was not created → first spacebar press crashed
    - removed dead `K_full = np.loadtxt` code
    - handles end-of-video instead of spinning/crashing
  - exports **ARKit-style raw files** for `parse_scanned_data.py`:
    - `Frames.txt` — one line per video frame, constant fx/fy/cx/cy
    - `ARposes.txt` — one line per video frame, camera-to-world in ARKit convention
    - `Box.txt` — object box pose/extents, identity rotation, 200 mm cube in the generated data
    - `Frames.m4v` — copy of the source video
  - detailed comments explain the coordinate math (`T_cw`, `T_wc`, `T_oc`, quaternion flip `diag(1,-1,-1)`).
- `detect_arucoboard_opencv.py` was renamed to `detect_arucoboard_opencv_stream.py` (live camera remains supported).
- `utils.py` was reformatted (tabs → spaces, black-like); no semantic changes found.
- `out/datasets/my_object2/`:
  - 759 `color/*.png` 512×512 crops
  - 759 `intrin_ba/*.txt`, 759 `poses_ba/*.txt`, 759 `reproj_box/*.txt`
  - `box3d_corners.txt` (200 mm cube)
  - `Frames.txt` / `ARposes.txt` with 881 frames (header + 881 lines)
- Not yet integrated into OnePose. No `OnePose/data/demo/my_object2`.

Potential issue to verify: calibration was done on 3840×2160 images, while the video/`my_object2` pipeline uses a 512×512 crop. The intrinsics passed to `crop_img_by_bbox` are the 3840×2160 matrix; confirm the video resolution matches the calibration resolution before trusting the poses.

### 5.9 `colmap/tmp.ipynb` — mask-filter prototype

- Reads a pycolmap reconstruction at `C:\Users\hiro\Desktop\colmap_4.0.4\building\dense\0\sparse`.
- `get_ponits_ids_outside_mask(images)`:
  - initialises a score for every `point3D_id` in every image
  - for each 2D observation, loads the SAM3 mask (`<image>.png`) and checks `mask[y, x] == 1`
  - increments the score if inside the mask
  - deletes keys whose score is non-zero → keeps only points never seen inside a mask
- Deletes those points and writes `building_masked`.
- Also inspects point tracks and the camera model (`cam_from_world`, `img_from_cam`).
- This is the direct ancestor of `OnePose/run.py::get_ponits_ids_outside_mask` and `postprocess` mask branch.

---

## 6. What currently works / does not work

| Item | Status |
|---|---|
| OnePose normal pipeline on official sample | **Works** — CMD 0.84/0.95/0.96 |
| OnePose normal pipeline on `test_coffee` | SfM + anno files complete; inference runs (425/426 frames); evaluation `nan` |
| Custom ArUco collector | **Works** — produced `my_object2` with 759 samples + ARKit files |
| Custom `my_object2` through OnePose | **Not done** |
| SAM3 mask generation | ~~10~~ 858 masks produced; stopped early; no batch automation |
| DINOv2 pair retrieval | Implemented but **buggy** (`shuffle=True`) |
| pycolmap mask SfM | Sparse model produced for ~~10~~ 858 frames |
| Mask-based 2D–3D pairing / inference | **Not done** — no feature/anno outputs |
| Git hygiene | Poor in `sam3`, `OnePoseDatasetCollector`; new OnePose source files ignored |

---

## 7. Known issues / risks (priority order)

1. **DINOv2 retrieval is incorrect** — `shuffle=True` in `src/sfm/dino_extractor.py`. Embeddings and `img_lists` are misaligned, so `pairs.txt` does not correspond to actual image similarity. Fix to `shuffle=False`.
2. **Mask branch does not produce inference-ready data** — `postprocess()` in `run.py` only filters and writes the sparse model. It skips `feature_process.get_kpt_ann(...)`, so there is no `feats-superpoint.h5` and no `anno/`. Add feature extraction/averaging on the filtered model, or write a separate pairing stage.
3. **Masks are only used after SfM** — background features still influence feature extraction, matching, and reconstruction. If the goal is object-only SfM, apply masks during feature extraction/matching or filter matches by mask.
4. **`pycolmap` is undeclared** — install it and add it to `pyproject.toml` / lock file.
5. **Stale shell scripts** — `parse_scanned_data.py` no longer accepts `--scanned_object_path`, but `scripts/preprocess+sfm.sh` and `scripts/demo_pipeline.sh` still pass it. `scripts/2d3dmatching_solo.sh` is also broken:
   ```
   +object_detect_mode="feature_matching"
   use_tracking=True \
   ```
   The missing `\` means `use_tracking` and `save_wis3d` are separate shell commands.
6. **`OnePose/.gitignore` ignores `src/`** — new modules (`colmap_reconstruction.py`, `dino_extractor.py`, `transforms.py`) are untracked and invisible. Remove `src/` from `.gitignore` or `git add -f` them.
7. **No `.gitmodules`** — root cannot restore `OnePose`/`sam3`. Add `.gitmodules` or vendor the repos.
8. **Root pointer stale** — root still points `OnePose` at `3429416`; commit the updated gitlink when the code is in a good state.
9. **`sam3` and collector work uncommitted** — 859 RGB frames, ~~10 masks~~ 858 masks, video, notebooks, collector changes. Decide what belongs in Git and what should be ignored (large data).
10. **`test_coffee` evaluation `nan`** — investigate GT poses / PnP success / scale before using it as a benchmark.
11. **Calibration may not match video resolution** — calibration images are 3840×2160; confirm `video.mp4` resolution and that the same intrinsics are valid.
12. **Mask filtering assumptions** — `mask == 1` fails if a mask is saved as 0/255; names assume `<image>.png.png`; resolution must match the images in the reconstruction.
13. **`coffee_mask` only 10 frames** — DINOv2 top-10 over 10 images degenerates to all 45 pairs, so retrieval has not actually been demonstrated at scale. Note: Fixed. Performed on all 858 images
14. **`inference.py` vs `inference_demo.py` duplication** — the user already noted this; consolidate eventually. - Note: `inference.py` and `inference_demo.py` do actually differ in the scope of use. `inference.py` should be used when we have ground truth and want to evaluate the results while `inference_demo.py` is used for inference without ground truth masks.

---

## 8. Recommended next steps

1. **Fix DINOv2 retrieval**
   - `shuffle=False`
   - pass `batch_size` through
   - consider returning CPU embeddings and storing image paths alongside them so order is explicit
   - rerun on 10+ frames and inspect `pairs.txt` for plausibility. - Note: Done.

2. **Finish the mask pipeline**
   - After deleting points, extract/average SuperPoint descriptors for the surviving 3D points and write the same `anno_2d.json`, `anno_3d_average.npz`, `anno_3d_collect.npz`, `idxs.npy` format that `inference.py` expects.
   - Or add a separate "mask pairing" script that consumes `sfm_model/0` and images and produces 2D–3D pairs directly.
   - Ensure the filtered model path and image directory are consistent (`sfm_model/0` vs `sfm_ws/model`).

3. **Decide resolution strategy**
   - Normal pipeline uses 512×512 crops.
   - Mask experiment uses 1440×1920 full frames.
   - Pick one for comparable experiments; if mixing, resize masks/points consistently and document the scale.

4. **Run `my_object2` through OnePose**
   - Copy `OnePoseDatasetCollector/out/datasets/my_object2` into `OnePose/data/demo/my_object2` (or a new object name).
   - Create `configs/preprocess/sfm_spp_spg_my_object2.yaml` and `configs/experiment/my_object2.yaml`.
   - Run `parse_scanned_data.py` → `run.py` → `inference.py`.
   - Verify calibration resolution and box scale.

5. **Clean Git state**
   - Remove `src/` from `OnePose/.gitignore`; track the three new modules.
   - Add `.gitmodules` or replace gitlinks with normal directories.
   - Commit `OnePoseDatasetCollector` changes (or add a root-level ignore entry if it should stay separate).
   - In `sam3`, decide whether to commit masks/code and ignore `images/rgb/`, `videos/`, and large notebooks.

6. **Modernize the run scripts**
   - Replace `--scanned_object_path` with Hydra config calls:
     ```
     python parse_scanned_data.py +preprocess=sfm_spp_spg_test_coffee
     python run.py +preprocess=sfm_spp_spg_test_coffee
     ```
   - Fix line continuations.
   - Ideally create one `run_pipeline.sh` with `OBJ_NAME` and mode switches (`normal` / `mask`).

7. **Debug `test_coffee` evaluation**
   - Confirm `poses/*.txt` exist for every test frame and are valid.
   - Check `Initialization.txt` (currently empty).
   - Log PnP inlier counts and pose predictions; find whether `pose_pred` is `None` or GT is missing.
   - Compare a few frames against the official sample.

8. **Add dependencies**
   - Add `pycolmap` to `pyproject.toml` and regenerate the lock file.
   - Align `opencv-python` vs `opencv-python-headless` so the Qt workaround does not regress.
   - Remove or update the editable `onepose @ d871429` pin in `requirements_locked.txt`.

9. **Measure the actual efficiency claim**
   - Number of pairs: pose co-visibility vs DINOv2 top-k.
   - Matching time and feature extraction time.
   - Reconstruction completeness (points, track lengths) and pose accuracy (CMD).
   - This will turn the prototype into diploma evidence.

---

## 9. Quick reference — important files

**Start here when resuming**
- `OnePose/notes.txt` — author's directory layout + object-visibility warning.
- `OnePose/run.py` — SfM/postprocess entry point; contains the new mask branch.
- `OnePose/parse_scanned_data.py` — Hydra preprocessing.
- `OnePose/src/sfm/pairs_from_poses.py` — co-visibility + DINOv2 retrieval.
- `OnePose/src/sfm/colmap_reconstruction.py` — pycolmap incremental SfM.
- `OnePose/src/sfm/dino_extractor.py` — DINOv2 embeddings (contains `shuffle=True` bug).
- `OnePose/src/sfm/transforms.py` — DINOv2 preprocessing.
- `OnePose/configs/preprocess/sfm_spp_spg_custom_object.yaml` — mask experiment config.
- `OnePose/configs/experiment/test_coffee.yaml` — custom inference config.
- `OnePose/scripts/*.sh` — old/stale helper scripts; read with caution.
- `OnePoseDatasetCollector/detect_arucoboard_video.py` — custom capture + ARKit export.
- `sam3/auth.ipynb` — SAM3 mask generation.
- `colmap/tmp.ipynb` — mask-filter prototype.

**Useful commands**
```bash
# Inspect notebook code/outputs
python _inspect_notebooks.py sam3/auth.ipynb colmap/tmp.ipynb

# Normal pipeline (from OnePose/)
python parse_scanned_data.py +preprocess=sfm_spp_spg_test_coffee
python run.py +preprocess=sfm_spp_spg_test_coffee
python inference.py +experiment=test_coffee

# Mask branch (current prototype; produces only sparse model)
python run.py +preprocess=sfm_spp_spg_custom_object

# Custom capture (from OnePoseDatasetCollector/)
python detect_arucoboard_video.py --video video.mp4 --intrin intrin \
    --config sl200_ml120 --name my_object3 --auto \
    --box-x 100 --box-y 100 --box-height 200 --box-c 0

# Git overview
git -C OnePose log --oneline --decorate -25
git -C OnePose status --ignored --short src
git -C sam3 status --short
git -C OnePoseDatasetCollector status --short
```

---

## 10. One-line mental model

> The baseline OnePose pipeline was successfully modernized and run on the official sample. The summer ended with two unfinished efficiency prototypes: **DINOv2 retrieval instead of pose co-visibility** and **SAM3 masks instead of 3D-box background filtering**, both aimed at cheaper, cleaner 2D–3D pairing. The missing link is turning the mask-filtered pycolmap reconstruction into the feature/`anno` files that OnePose inference and pairing consume.
