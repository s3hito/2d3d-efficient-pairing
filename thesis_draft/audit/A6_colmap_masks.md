# Audit A6 — pycolmap reconstruction and mask filtering

## Reconstruction (`src/sfm/colmap_reconstruction.py`)

`reconstruct(cfg)`:

1. reads `cfg.dataset.outputs_dir` (mask branch: `<obj>/sfm_model/`);
2. uses `<data_dir>/<obj_name>-annotate/color` (full-resolution images);
3. calls `pycolmap.extract_features(..., device=cpu)`;
4. calls `pycolmap.import_images(...)` (after extraction);
5. imports `sfm_model/pairs.txt` and matches with
   `pycolmap.match_image_pairs`;
6. runs `pycolmap.incremental_mapping(...)` and writes `sfm_model/0/`.

No SIFT/feature parameters are set. The stored models have 858 cameras,
all `SIMPLE_RADIAL`, 1440×1920, one camera per image.

## Measured reconstructions

| quantity | raw (`sfm_model/raw`) | filtered (`sfm_model/0`) |
|---|---:|---:|
| registered images | 858 | 858 |
| cameras | 858 | 858 |
| 3D points | **171 065** | **99 550** |
| observations (2D–3D) | 1 408 164 | 824 678 |
| mean / median track | 8.23 / 4 | 8.28 / 4 |
| max track | 444 | 437 |
| points with track 2 | 6 524 | 4 639 |
| mean observations per image | 1 641.2 | 961.2 |
| camera model | `SIMPLE_RADIAL`, f median 1552.8 px (range 1520.3–1608.8), k median 0.0059 | same |

The raw copy was supplied by the author on 2026-12-08. It has no
`database.db`; it is the reconstruction before mask filtering.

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
- Mask name is `image.name.lower()`, with `<frame>.png`.
- Resolution matches because reconstruction images are full-resolution.
- **Semantics:** keep points seen inside an object mask at least once;
  delete points that were never inside any mask. `colmap/tmp.ipynb` uses
  the same rule.

## Corrected filtering result

On the **raw** model with 171 065 points:

| rule | kept | deleted | share kept |
|---|---:|---:|---:|
| no filter | 171 065 | 0 | 100.0 % |
| at least once inside (current) | **99 550** | **71 515** | **58.2 %** |
| majority of projections inside | 94 982 | 76 083 | 55.5 % |
| inside in every observation | 80 074 | 90 991 | 46.8 % |

The current rule therefore removes **41.8 %** of points, not zero. The
earlier audit mistake came from scoring only the already-filtered model:
on that model every surviving point is trivially inside at least once.
The raw model resolves it.

One mask (`128.png`) is empty. Under the current rule it contributes
nothing and is harmless; under a stricter “always inside” rule it could
wrongly remove points visible only in that frame.

## Scale

Incremental SfM has no metric scale. The mask branch never uses
`Box.txt`, ArUco corners, or `poses/`, so nothing recovers metres.
Downstream OnePose components (3D box filtering, PnP `scale=1000`, CMD
in centimetres) assume a consistent metric scale. This remains a
blocker for inference, independently of missing annotations.

The `test_coffee` `nan` has a different, verified cause — see A7.
