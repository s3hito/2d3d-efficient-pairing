# Audit A6 — pycolmap reconstruction and mask filtering

## Reconstruction (`src/sfm/colmap_reconstruction.py`)

`reconstruct(cfg)`:

1. `output_path = cfg.dataset.outputs_dir` (mask branch: `<obj>/sfm_model/`);
2. `image_dir = <data_dir>/<obj_name>-annotate/color` (full-resolution images);
3. opens/reads `database.db` (prints existing images), then
   `pycolmap.extract_features(database_path, image_path, device=cpu)`;
4. `pycolmap.import_images(database_path, image_dir)` — called **after**
   extraction;
5. pairs are imported from `sfm_model/pairs.txt`
   (`ImportedPairingOptions.match_list_path`) and matched with
   `pycolmap.match_image_pairs` (default matcher);
6. `pycolmap.incremental_mapping(database_path, image_path, output_path)` writes
   `sfm_model/0/`.

No SIFT/feature parameters are set, so pycolmap's defaults are used (SIFT,
`SIMPLE_RADIAL` camera, one camera per image because no camera sharing is
requested). Verified on the stored model: **858 cameras, all `SIMPLE_RADIAL`,
1440×1920**, one image per camera.

## Measured reconstruction (`coffee_mask`, `sfm_model/0`, 2026-11-07)

| quantity | value |
|---|---|
| registered images | 858 |
| 3D points | 99 550 |
| observations (2D–3D) | 824 678 |
| mean / median track length | 8.28 / 4 |
| max track length | 437 |
| mean observations per image | 961.2 |
| `database.db` size | 789 MB (789 262 336 B) |
| pairs | 4 331 |
| camera model | `SIMPLE_RADIAL`, 1440×1920, one camera per image (858); median f=1552.8 px (range 1520.3–1608.8), median k=0.0059 |

This model is **not** the 10-frame / 30 KB model described in the overview; the
full 858-frame run replaced it.

## Mask filter (`run.py:155-189`) — verified semantics

```
point_scores = {p.point3D_id: 0 for every observation in every image}
for every image:
    mask = cv2.imread(<obj>-annotate/masks/<image.name.lower()>, GRAYSCALE)
    for every 2D observation p:
        if mask[int(p.y), int(p.x)] == 1:  point_scores[p.point3D_id] += 1
for key in point_scores:
    if point_scores[key] != 0: del point_scores[key]
return point_scores            # -> delete_point3D for each returned id
```

- Indexing is `mask[row=y, col=x]` — correct for OpenCV arrays.
- Mask name is `image.name.lower()`, no extra `.png` (fixed in `5f0422a`).
- Resolution matches because reconstruction images are full-resolution.
- **Semantics:** the function removes from the dictionary every point that was
  inside a mask **at least once** and returns the remaining points, i.e. points
  that were never inside any mask. `postprocess` deletes exactly those returned
  points. Net effect: **keep points that were seen inside the object mask at
  least once, delete points that never were.** This is the intended object
  filtering, and `colmap/tmp.ipynb` (cells 2-3) uses the identical rule.
- **Real weakness:** the "at least once" rule is very permissive. On the
  858-frame `coffee_mask` reconstruction, **all 99 550 points are inside a mask
  in at least one view**, so the filter deletes **zero** points. A majority
  rule would still keep 94 982 points (95.4 %); a stricter "inside in every
  observation" rule would keep 80 074 (80.4 %). The masks therefore remove
  almost nothing on this dataset, and the 858-frame reconstruction is already
  strongly object-centric.
- **Consequence for the stored model:** because the rule is a no-op here, we
  cannot tell from the file whether `postprocess` ran; the 99 550 points are
  consistent with both "raw" and "filtered". The thesis must not claim a
  measured reduction.
- One mask (`128.png`) is empty. Under this rule it simply contributes no
  "inside" evidence; it does not crash the filter.

## Scale

Incremental SfM has **no metric scale**; the model's coordinates are arbitrary.
The mask branch never uses `Box.txt`, ArUco corners, or `poses/`, so nothing
recovers metres. Downstream OnePose components (3D box filtering, PnP scale
`scale=1000` in `inference.py:155`, CMD in centimetres) assume a consistent
metric scale. This is the most plausible cause of unusable poses on
mask-branch objects, in addition to the missing annotation files. (The
`test_coffee` `nan` has a different, verified cause — see A7.)
