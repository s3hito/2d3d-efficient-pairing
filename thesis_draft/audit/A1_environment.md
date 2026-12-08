# Audit A1 — environment and packaging (OnePose)

Scope: `OnePose/` at HEAD `5f0422a` (2026-12-07), branch `main`.
Baseline for "what changed": `cffe7e8` ("OnePose. Initial commit. Not functioning").

## Versions actually installed (`onepose312`)

| package | version |
|---|---|
| Python | 3.12.13 (Anaconda) |
| torch | 2.13.0+cu130 |
| torchvision | 0.28.0+cu130 |
| CUDA runtime shipped with wheel | cu130 |
| OpenCV | `opencv-python-headless==5.0.0.93`; plain `opencv-python` absent |
| pycolmap | 4.1.1 |
| numpy | 2.5.2 (lock file says 2.4.6) |
| hydra-core / omegaconf | 1.3.4 / 2.3.1 |
| pytorch-lightning | 2.6.5 |
| wis3d | 2.0.3 (GitHub release wheel) |
| h5py / scipy / matplotlib / transforms3d | 3.16.0 / 1.17.1 / 3.11.0 / 0.4.2 |

`pip freeze` reports 224 packages. The environment is reproducible only through
`requirements_locked.txt`, which still contains an editable pin
`-e git+https://github.com/s3hito/OnePose.git@d871429...` (`requirements_locked.txt:81`).
Installing the lock file can therefore silently replace the checkout with an older commit.

## Compatibility fixes (code → evidence → commit)

| file | problem | fix in repo | commit |
|---|---|---|---|
| `src/utils/vis_utils.py:14` | `matplotlib.cm.get_cmap` removed in modern Matplotlib | `matplotlib.colormaps["jet"]` | `1da8580` |
| `src/utils/colmap/database.py:127` | deprecated `ndarray.tostring()` | `ndarray.tobytes()` | `b04e72a` |
| `src/models/extractors/SuperPoint/superpoint.py:87-89` | `grid_sample` needs `align_corners` for current PyTorch | pass `align_corners=True` | part of the port, see `git diff cffe7e8..HEAD` |
| `inference.py:55`, `inference_demo.py:82` | checkpoint loaded on the wrong device / unsafe pickles rejected | `map_location="cuda:0"`, `weights_only=False` | `b367c12`, `0d8e274` |
| `src/sfm/postprocess/filter_points.py` + `configs/preprocess/*.yaml` | `merge()` broke when no point passed the filter; temporary handling removed | `redo: True` reruns extraction instead | `84bde1d`, `3f1863d` |
| Qt plugin crash after `cv2.imshow` | headless OpenCV | `QT_QPA_PLATFORM=offscreen`, then `opencv-python-headless` | `020d7a1`, `d871429` |
| Wis3D | wheel named in upstream README too old | installed 2.0.3 GitHub release wheel | `16e6a64` |
| `pyproject.toml` | Python 3.7/conda env replaced | PEP 621 project, `requires-python >=3.12,<3.13`, torch installed separately | `c492c79` |

## Inconsistencies that remain

- `pyproject.toml` declares `opencv-python>=4.9`; the working env has only
  `opencv-python-headless`. Installing from `pyproject.toml` can reintroduce the Qt crash.
- `pycolmap` is imported by `run.py:8` and `src/sfm/colmap_reconstruction.py:1`
  but is declared in neither `pyproject.toml` nor `requirements_locked.txt`.
- `src/onepose.egg-info/top_level.txt` maps `sfm`, `models`, `utils`, … to `src/`,
  which is why `from sfm.transforms import ...` works (`dino_extractor.py:3`).
- `requirements_locked.txt` pins the project itself to `d871429`, 13 commits behind HEAD.
- `.gitignore` no longer ignores `src/` (fixed in `5f0422a`), so the three new modules are tracked now.

## Hardware / OS

Author-confirmed for the final experiments: **NVIDIA GTX 1650, 4 GB VRAM, 16 GB RAM**.
The existing thesis text (`main.txt:204`) says GTX 1660 / i5-9300H, which is stale.
The workspace is a WSL2/Ubuntu environment (`/home/hiro/...`). Driver version and exact
Ubuntu release are not recorded → `\todo` in the text.

## Surprises

- `run.log` spans 2026-08-18 … 2026-11-07 and contains only 112 lines; the
  pycolmap mask run (2026-11-06/07) prints to stdout and leaves **no timing lines**.
- The normal test_coffee run of 2026-11-04 logs SuperPoint export in 5 s and
  SuperGlue matching in 63 s (172 images, 860 pairs). Triangulation starts at
  15:45:25 and there is no further line; the model but no timing is recorded.
