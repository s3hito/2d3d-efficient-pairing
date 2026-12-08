# Audit A3 — custom capture (OnePoseDatasetCollector)

Purpose: experimental replacement for the iOS capture path after the
OnePose iOS app servers became unavailable. It was used to test the
original OnePose pipeline in Python 3.12/PyTorch, not as part of the
current mask branch. The captured object in `my_object2` is a small mug
placed in the centre of the ArUco board.

Based on `siatheindochinese/OnePoseDatasetCollector` (2023). The
original supports live webcam/RealSense capture with spacebar saving.
The new file is `detect_arucoboard_video.py` (648 lines, untracked at
`5f0422a`), which adds video-file input, frame stepping, headless
`--auto` saving and ARKit-style export.

## Calibration

- `calib/calib.py` — 5×5 chessboard, `cv2.findChessboardCorners`, sub-pixel
  refinement, `cv2.calibrateCamera`; writes `calib/intrin.txt` with `np.savetxt`.
- `calib/img/` has 8 JPGs (plus 8 Windows `Zone.Identifier` sidecars), not 10
  as the overview says. Resolution 3840×2160 (verified by reading one image
  with OpenCV).
- `calib/intrin.txt` = `configs/intrin/intrin.txt`:
  `fx=4770.2329349616675`, `fy=4880.24528000971`, `cx=2053.265434626775`,
  `cy=1093.3440884239876`.

## Video

`video.mp4` and `out/datasets/my_object2/Frames.m4v`: **3840×2160, 881 frames,
23.99 fps** (OpenCV). The calibration resolution therefore **matches** the video
resolution; the risk flagged in the overview ("calibration may not match video")
is not a problem for this dataset.

## Board / trajectories

- Board config `sl200_ml120.json`: `sl=200` mm (square length), `ml=120` mm
  (marker length), ids `[0,1,2,3]`; both are passed to
  `cv2.aruco.CharucoBoard((3,3), sl, ml, ...)`.
- Diamond-shaped board built in `build_board()` (`detect_arucoboard_video.py:123-145`).
- Object box in `--auto` mode: half-widths `x=y=100` mm, full height `z=200` mm,
  bottom at `c=0` (`main()` defaults, lines 473-480; run in `run_auto`, line 362).
  This is a 200×200×200 mm cube.
- Auto mode saves a sample whenever markers are detected **and** `solvePnP`
  succeeds (`run_auto`, lines 400-412), so sample indices are a compact
  `0..758` counter, **not** video frame indices.

## Produced dataset `out/datasets/my_object2/`

| item | count / value |
|---|---|
| `color/*.png` | 759 (512×512 crops) |
| `intrin_ba/*.txt`, `poses_ba/*.txt`, `reproj_box/*.txt` | 759 each |
| `Frames.txt`, `ARposes.txt` | header + **881** lines each |
| `Box.txt` | 200×200×200 mm cube, identity rotation, centre at z=100 |
| `Frames.m4v` | copy of `video.mp4` |
| `box3d_corners.txt` | 8 corners of the cube |

## Coordinate math (as implemented)

Notation: `F = diag(1,-1,-1)`, `T_ab` maps points from frame `b` to frame `a`
(`p_a = T_ab p_b`). `solvePnP` in `process_frame` (lines 176-197) returns the
raw board→camera rotation `R_ob` and translation `t`; the code right-multiplies
the rotation by `F` (`rmat = Rodrigues(rvec) @ Rx180`) to match ARKit's
camera-local y-up/z-backward convention. The matrix stored in `poses_ba/` is
therefore `T = [R_ob F | t]` (object/board → camera, OpenCV axes plus the flip).

Export (`export_arkit_files`, lines 310-314):

```
T_co = inv(T)                       # camera → object/board
position = T_co[:3,3] = -F R_ob^T t
R_store  = T_co[:3,:3] @ F = F R_ob^T F
quaternion = mat2quat(R_store)      # (w,x,y,z)
```

Read side (`parse_scanned_data.py:220-232`):

```
R_arkit = quat2mat(q) @ F = F R_ob^T          # camera → world, ARKit axes
P       = [R_arkit | position]                # camera → world (named T_cw in code)
T_wc    = inv(P) = [R_ob F | t]               # world → camera
T_ow    = box pose (identity rotation, translation [0,0,c+z/2])
T_oc    = T_wc @ T_ow = [R_ob F | t + R_ob F (0,0,c+z/2)]
```

So the round trip recovers the original board→camera pose and then moves the
origin to the **box centre** via `T_ow`, which is exactly the object pose that
OnePose expects. `Box.txt` stores full extents `(2x, 2y, z)`; `get_bbox3d()`
halves them (`parse_scanned_data.py:91-108`), matching `run_auto`'s `bbox3d`
(lines 363-364).

## Bugs fixed relative to the 2023 original

Documented in the module docstring (`detect_arucoboard_video.py:1-65`):
`--intrin` was ignored; `reproj_box/` was never created (first save crashed);
dead `K_full = np.loadtxt` removed; end-of-video not handled.

## Open risk found during the audit

`parse_scanned_data.parse_video()` consumes `reproj_box/<frame_index>.txt` for
video frames (`parse_scanned_data.py:148-151`), while the collector writes
`reproj_box/<sample_index>.txt` (`detect_arucoboard_video.py:407-411`). After the
first failed detection these indices diverge. If the whole collector output
folder (including its `reproj_box/`, `poses_ba/`, `intrin_ba/`) is used directly
as `*-annotate`, the crops are taken with boxes belonging to other frames.
Using only the raw ARKit files (`Frames.txt`, `ARposes.txt`, `Box.txt`,
`Frames.m4v`) in a clean folder avoids the problem, because `parse_scanned_data`
then regenerates `reproj_box/` itself. This is a hypothesis consistent with the
author's report that `my_object2` gave unstable results; it is not proven.
