# Audit A2 — data layout and configuration (OnePose)

## Entry points are Hydra now

- `parse_scanned_data.py:275-297` — `@hydra.main(config_path='configs/', config_name='config.yaml')`,
  data root read from `cfg.dataset.data_dir` (first space-separated token).
- `run.py:225-231` and `inference.py:201-206` — dispatch on `cfg.type` (`sfm` / `inference`).
- `configs/config.yaml` — new key `sfm.use_sam3_masks: False`; `work_dir` is the Hydra runtime cwd.

## Directory contract

- `src/utils/path_utils.py:22-65` now reads `<seq>/poses/` and `<seq>/intrin/`
  (the old `poses_ba/` / `intrin_ba/` names are gone). `inference.py` still expects
  `intrin_ba/` / `poses_ba/` in its *test* sequence through the same helper, because
  the helper only replaces the `color` component; the resulting paths are
  `<seq>/intrin_ba/` and `<seq>/poses/` — this asymmetry is real and is what makes
  `test_coffee` evaluation fail (see A7).
- `parse_scanned_data.py` no longer creates `poses_ba`/`intrin_ba` symlinks
  (`git diff cffe7e8..HEAD -- parse_scanned_data.py`, removed block after line 243).
- SfM output moved from `data/sfm_model/<object>` to `<object>/sfm_model`
  (`configs/preprocess/*.yaml`; commit `0c29d96`).

## Configs

| config | purpose | values that matter |
|---|---|---|
| `configs/config.yaml` | global | `sfm.use_sam3_masks=False` |
| `configs/preprocess/sfm_spp_spg_test_coffee.yaml` | known-pose pipeline on test_coffee | `obj_name=test_coffee`, `down_ratio=5`, `covis_num=10`, `rotation_thresh=50`, `max_num_kp3d=2500` |
| `configs/preprocess/sfm_spp_spg_custom_object.yaml` | mask branch | `obj_name=coffee_mask`, `use_sam3_masks=True`, `down_ratio=1`, `covis_num=10` |
| `configs/experiment/test_sample.yaml` | official sample inference | `GT_present=True`, one sequence `matchafranzzi-4` |
| `configs/experiment/test_coffee.yaml` | coffee inference | `GT_present=False`, `object_detect_mode='GT_box'`, input `${scan_data_dir}/test_coffee test_coffee-test` |
| `configs/experiment/custom_object.yaml` | template | still `obj_name: test_mug` |

## Removed / changed behaviour

- The `_ba` symlink workaround (commit `bc3939e`) was removed in `f75af58`;
  `path_utils` and `run.py` now use `poses/` + `intrin/` directly.
- `dataset.outputs_dir` no longer accepts a `{}` placeholder (`19e9349` ff.).
- `redo: True` in the working configs deletes and recreates the whole
  `outputs_superpoint_superglue` directory before every SfM run (`run.py:135-138`).

## Helper scripts

`scripts/preprocess+sfm.sh` and `scripts/demo_pipeline.sh` still pass
`--scanned_object_path`, which `parse_scanned_data.py` no longer accepts
(`scripts/preprocess+sfm.sh:12`). `scripts/2d3dmatching_solo.sh` is missing a
line continuation before `use_tracking=True` (`scripts/2d3dmatching_solo.sh:11-13`).
`scripts/sfm_solo.sh` was updated in `5f0422a` to the mask config.

## Discrepancy with the overview

The overview says `parse_scanned_data.py` "processes `*-annotate` and `*-test`
folders"; code confirms (`parse_scanned_data.py:282-293`), but it iterates
`seq_dirs[::-1]` — reversed alphabetical order, so the order of processing is
not the order on disk. This matters only for logging, not for results.
