# Audit A7 — downstream integration and results

## Normal pipeline (known poses) — complete

`run.py sfm` + `postprocess` produce, under
`data/demo/test_coffee/sfm_model/outputs_superpoint_superglue/`:

| artefact | size |
|---|---|
| `feats-superpoint.h5` | 99 MB |
| `matches-superglue.h5` | 4.6 MB |
| `pairs-covis10.txt` | 860 pairs |
| `sfm_ws/model`, `sfm_empty/`, `tkl_model/` | present |
| `anno/anno_2d.json` | 62 863 B |
| `anno/anno_3d_average.npz` | 3 097 902 B |
| `anno/anno_3d_collect.npz` | 26 314 254 B |
| `anno/idxs.npy` | 12 040 B |
| `model.ply` | 120 KB |

`inference.py` needs exactly the four `anno/` files plus `idxs.npy`
(`inference.py:17-22, 113-130`).

## Mask branch — not end-to-end

`run.py::postprocess` mask branch (`run.py:215-223`) only reads
`sfm_model/0`, deletes points returned by `get_ponits_ids_outside_mask`, and
writes `sfm_model/0` again. It never calls
`feature_process.get_kpt_ann(...)` (`run.py:214` is the normal branch). Therefore
the mask branch produces **no** `feats-superpoint.h5` and **no** `anno/`.
`inference.py` cannot consume it. This matches the overview and remains true at
`5f0422a`.

## `test_coffee` evaluation `nan` — verified cause

The evaluation file `runs/eval/test_sample/sfm_modeltest_coffee-test.txt`
contains `cmd1/cmd3/cmd5 = nan`.

Chain of evidence:

1. `configs/experiment/test_coffee.yaml` sets `object_detect_mode: 'GT_box'` and
   input `test_coffee test_coffee-test`.
2. `inference.py:25-34` then globs `<seq>/color/*.png`.
3. `test_coffee-test/` contains **only** `color_full/` (426 files), plus
   `Frames.m4v`, `Frames.txt`, `Initialization.txt`, `pred_vis/`, `Depth/`,
   `Confidence/`. It has **0** `color/`, **0** `poses/`, **0** `intrin_ba/`
   (measured).
4. `parse_scanned_data.data_process_test` (`parse_scanned_data.py:248-271`)
   only writes `color_full/`; it even deletes `Box.txt` and `ARposes.txt` from
   the test folder. So the missing directories are expected.
5. With an empty `img_lists`, the DataLoader loop never runs and
   `Evaluator.summarize()` returns `np.mean([])` → `nan`
   (`cmd_evaluator.py:50-62`).
6. Separately, `inference_demo.py` uses `color_full/` (`inference_demo.py:38`)
   and produced the 425 files in `test_coffee-test/pred_vis/`.

So `nan` is **not** evidence of PnP/scale failure on test_coffee; it is an
entry-point/input-layout mismatch: `inference.py` was asked to evaluate a test
sequence that has no cropped RGB frames and no ground-truth poses. The author's
own note in the overview (test_coffee has no GT) is consistent.

## Official sample

`runs/eval/test_sample/0501-matchafranzzi-boxmatchafranzzi-4.txt`:

```
cmd1: 0.8398576512455516
cmd3: 0.9483985765124555
cmd5: 0.9644128113879004
```

Only `matchafranzzi-4` is evaluated (`configs/experiment/test_sample.yaml`,
562 frames). The other three sequences exist (596, 518, 753 frames) but are not
in the config.

## `my_object2`

The dataset was never copied into `OnePose/data/demo/` in the current tree
(only `coffee_mask` and `test_coffee` exist). The author reports that it was run
after August with unstable detections and failures when the object was blurred
or missed. There is no result file in the repo to cite → `\todo` / author
statement in the text.

## `inference.py` vs `inference_demo.py`

They are not duplicates. `inference.py` evaluates a sequence with GT poses and
crops (`color`, `poses`, `intrin_ba`); `inference_demo.py` runs on `color_full`
and writes `pred_vis/` + a demo video. The script note in
`scripts/2d3dmatching_solo.sh` suggests dropping the demo path, but the code
still needs both for different purposes.
