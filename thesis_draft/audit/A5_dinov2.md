# Audit A5 — DINOv2 pair selection (OnePose)

Purpose: experimental replacement for missing camera poses in the mask
branch. DINOv2 pair selection was **not** part of the original OnePose
plan. A cheaper baseline (fixed window of 5–10 adjacent frames) was
identified but not evaluated.

## Code

- `src/sfm/dino_extractor.py`
  - model `torch.hub.load('facebookresearch/dinov2', 'dinov2_vitb14_reg')` (line 28);
  - `forward_features(...)['x_norm_clstoken']` — the CLS token (lines 40-42);
  - `DataLoader(..., batch_size=batch_size, shuffle=False, num_workers=0)` (line 32);
    `batch_size` **is** passed through by `pairs_from_retrieval(..., batch_size=16)`.
  - returns a CUDA tensor (`global_embeds`).
- `src/sfm/transforms.py:77-90` — `Resize(256, bicubic)`, `CenterCrop(224)`,
  `ToTensor`, ImageNet mean/std normalisation. Because `dino_extractor` applies
  `ToTensor()` first and then this transform, the effective pipeline is
  RGB → tensor → resize short side 256 → centre crop 224 → normalise.
- `src/sfm/pairs_from_poses.py:41-58`
  - L2-normalise embeddings, cosine similarity `sim = E Eᵀ`;
  - zero the diagonal; for each row take `argsort` descending, first `k`;
  - append `(i, j)` only when `i < j`;
  - write one pair per line to `pairs.txt` (basenames).
- `src/sfm/pairs_from_poses.py:61-96` — `covis_from_pose` still computes
  `pose_lists` first, but with `cfg.sfm.use_sam3_masks=True` it dispatches to
  `pairs_from_retrieval` and never reads the pose files.

## Known bug (fixed) and remaining traps

- The overview's `shuffle=True` bug is fixed: `shuffle=False` (line 32). The
  current code aligns embeddings with `img_lists`.
- Retrieval is **directional**: row `i` takes its `k` nearest neighbours, but
  only `j > i` is written. A pair can therefore be missing even if `i` is in
  `j`'s top-k. `k = cfg.sfm.covis_num = 10`.
- The 224 px centre crop discards part of a non-square frame. `Resize(256)`
  scales the **shorter** edge to 256; for the 1440×1920 portrait frames that
  gives 256×341, and the 224×224 crop keeps 87.5 % of the width and 65.7 % of
  the height, i.e. about 57 % of the frame area. For the 512×512 crops it keeps
  76.6 % of the area. This is a design limitation, not a bug: the global
  descriptor sees only the centre.
- `torch.hub.load` uses the default hub cache; the local `dinov2/` clone is not
  wired in. First run needs network access.

## Measured behaviour on `coffee_mask` (858 frames, k=10)

| quantity | value |
|---|---|
| written pairs | 4 331 |
| exhaustive N(N−1)/2 | 367 653 |
| share of exhaustive | 1.18 % |
| median frame-index gap | 4 |
| share of pairs with gap ≤ 5 | 62.9 % |
| share with gap ≤ 15 | 77.4 % |
| mean gap | 47.3 |

Interpretation: DINOv2 retrieval works (visually similar frames are retrieved,
including some far-apart views), but most selected pairs are near-duplicates
from the same short time window. That is cheap, but a pair with a 1-frame
baseline contributes little triangulation geometry.
