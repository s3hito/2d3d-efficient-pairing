"""Read-only measurements for the thesis draft.

Run from the repository root with the `onepose312` conda environment:

    conda activate onepose312
    python thesis_draft/scripts/measure.py

Every number printed here is derived from files that are present in the
repository; nothing is estimated.
"""
import glob
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np
import pycolmap

ROOT = Path(__file__).resolve().parents[2]
ONEPOSE = ROOT / "OnePose"
OUT = ROOT / "thesis_draft" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

result = {}

# --------------------------------------------------------------------------
# 1. pair counts
# --------------------------------------------------------------------------
normal_imgs = glob.glob(str(ONEPOSE / "data/demo/test_coffee/test_coffee-annotate/color/*.png"))
normal_imgs = [p for p in normal_imgs if int(os.path.basename(p).split(".")[0]) % 5 == 0]
mask_imgs = glob.glob(str(ONEPOSE / "data/demo/coffee_mask/coffee_mask-annotate/color/*.png"))

pairs_covis = (ONEPOSE / "data/demo/test_coffee/sfm_model/outputs_superpoint_superglue/pairs-covis10.txt")
covis_lines = [l for l in pairs_covis.read_text().strip().splitlines() if l]
pairs_dino = (ONEPOSE / "data/demo/coffee_mask/sfm_model/pairs.txt")
dino_lines = [l for l in pairs_dino.read_text().strip().splitlines() if l]


def frame_gaps(lines):
    gaps = []
    for line in lines:
        a, b = line.split()
        a, b = os.path.basename(a), os.path.basename(b)
        gaps.append(abs(int(a.split(".")[0]) - int(b.split(".")[0])))
    gaps = np.array(gaps)
    return {
        "n": int(len(gaps)),
        "mean_gap": float(gaps.mean()),
        "median_gap": float(np.median(gaps)),
        "le5": float((gaps <= 5).mean()),
        "le15": float((gaps <= 15).mean()),
        "max": int(gaps.max()),
    }


result["pairs"] = {
    "normal_downsample5_images": len(normal_imgs),
    "normal_downsample5_exhaustive": len(normal_imgs) * (len(normal_imgs) - 1) // 2,
    "normal_covis_pairs": len(covis_lines),
    "normal_covis_gap": frame_gaps(covis_lines),
    "mask_images": len(mask_imgs),
    "mask_exhaustive": len(mask_imgs) * (len(mask_imgs) - 1) // 2,
    "mask_dino_pairs": len(dino_lines),
    "mask_dino_gap": frame_gaps(dino_lines),
}

# --------------------------------------------------------------------------
# 2. reconstruction statistics
# --------------------------------------------------------------------------
rec = pycolmap.Reconstruction(str(ONEPOSE / "data/demo/coffee_mask/sfm_model/0"))
raw = pycolmap.Reconstruction(str(ONEPOSE / "data/demo/coffee_mask/sfm_model/raw"))


def reconstruction_stats(r):
    track = np.array([p.track.length() for p in r.points3D.values()])
    ns_obs = np.array([sum(1 for q in im.points2D if q.has_point3D()) for im in r.images.values()])
    focal = np.array([c.params[0] for c in r.cameras.values()])
    radial = np.array([c.params[3] for c in r.cameras.values()])
    return {
        "images": r.num_images(),
        "cameras": r.num_cameras(),
        "points3D": r.num_points3D(),
        "observations": int(ns_obs.sum()),
        "mean_track_length": float(track.mean()),
        "median_track_length": float(np.median(track)),
        "max_track_length": int(track.max()),
        "points_with_track_2": int((track == 2).sum()),
        "mean_observations_per_image": float(ns_obs.mean()),
        "camera_models": dict(Counter(c.model_name for c in r.cameras.values())),
        "camera_size": sorted({(c.width, c.height) for c in r.cameras.values()}),
        "camera_focal_median": float(np.median(focal)),
        "camera_focal_min": float(focal.min()),
        "camera_focal_max": float(focal.max()),
        "camera_radial_median": float(np.median(radial)),
        "camera_radial_min": float(radial.min()),
        "camera_radial_max": float(radial.max()),
    }


result["reconstruction"] = reconstruction_stats(rec)
result["reconstruction_raw"] = reconstruction_stats(raw)

# --------------------------------------------------------------------------
# 3. mask statistics and per-point inside-mask scores
# --------------------------------------------------------------------------
mdir = ONEPOSE / "data/demo/coffee_mask/coffee_mask-annotate/masks"
mask_files = sorted(mdir.glob("*.png"))
areas = np.array([cv2.imread(str(p), cv2.IMREAD_GRAYSCALE).mean() for p in mask_files])
result["masks"] = {
    "files": len(mask_files),
    "mean_area_fraction": float(areas.mean()),
    "median_area_fraction": float(np.median(areas)),
    "min_area_fraction": float(areas.min()),
    "max_area_fraction": float(areas.max()),
    "min_frame": mask_files[int(areas.argmin())].name,
    "max_frame": mask_files[int(areas.argmax())].name,
}

inside = defaultdict(int)
total = defaultdict(int)
for image_id, im in raw.images.items():
    m = cv2.imread(str(mdir / im.name.lower()), cv2.IMREAD_GRAYSCALE)
    h, w = m.shape
    for p in im.points2D:
        if not p.has_point3D():
            continue
        x, y = np.array(p.xy, dtype=int)
        total[p.point3D_id] += 1
        if 0 <= y < h and 0 <= x < w and m[y, x] == 1:
            inside[p.point3D_id] += 1

pids = list(total)
frac = np.array([inside[k] / total[k] for k in pids])
result["mask_scores"] = {
    "points": len(pids),
    "ever_inside": int((frac > 0).sum()),
    "majority_inside": int((frac > 0.5).sum()),
    "all_inside": int((np.array([inside[k] for k in pids]) == np.array([total[k] for k in pids])).sum()),
    "deleted_ever": int((frac == 0).sum()),
    "deleted_majority": int((frac <= 0.5).sum()),
    "deleted_all": int((np.array([inside[k] for k in pids]) != np.array([total[k] for k in pids])).sum()),
    "median_fraction": float(np.median(frac)),
    "mean_fraction": float(frac.mean()),
    "frac_ge_25pct": int((frac >= 0.25).sum()),
    # points that the run.py / tmp.ipynb rule deletes (never inside):
    "points_outside_all_masks_to_delete": int((frac == 0).sum()),
}

# --------------------------------------------------------------------------
# 4. logged timings (from run.log)
# --------------------------------------------------------------------------
log = (ONEPOSE / "run.log").read_text(errors="replace").splitlines()
stamps = []
for line in log:
    m = re.match(r"\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", line)
    if m:
        stamps.append((m.group(1), line))
result["log_lines"] = len(log)
result["log_first"] = stamps[0][0] if stamps else None
result["log_last"] = stamps[-1][0] if stamps else None
# feature/matching/triangulation timings of the 2026-11-04 test_coffee run
sub = [(t, l) for t, l in stamps if t.startswith("2026-11-04")]
def delta(a, b):
    from datetime import datetime
    fmt = "%Y-%m-%d %H:%M:%S"
    return (datetime.strptime(b, fmt) - datetime.strptime(a, fmt)).total_seconds()
feat = [(t, l) for t, l in sub if "Exporting features" in l]
match = [(t, l) for t, l in sub if "Exporting matches" in l]
result["timings_test_coffee_2026_11_04"] = {
    "feature_export_start": feat[0][0] if feat else None,
    "feature_export_end": next((t for t, l in sub if "Finishing exporting features" in l), None),
    "match_start": match[0][0] if match else None,
    "match_end": next((t for t, l in sub if "Finishing exporting matches" in l), None),
    "triangulation_start": next((t for t, l in sub if "Running the triangulation" in l), None),
    "next_log_entry": sub[-1][0] if sub else None,
}
t = result["timings_test_coffee_2026_11_04"]
if t["feature_export_start"] and t["feature_export_end"]:
    t["feature_seconds"] = delta(t["feature_export_start"], t["feature_export_end"])
if t["match_start"] and t["match_end"]:
    t["match_seconds"] = delta(t["match_start"], t["match_end"])

# --------------------------------------------------------------------------
# 5. dataset / collector facts
# --------------------------------------------------------------------------
mp4 = ONEPOSE.parent / "OnePoseDatasetCollector" / "video.mp4"
cap = cv2.VideoCapture(str(mp4))
result["collector_video"] = {
    "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
    "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
    "frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
    "fps": float(cap.get(cv2.CAP_PROP_FPS)),
}
cap.release()
result["collector_dataset"] = {
    "color_samples": len(list((ONEPOSE.parent / "OnePoseDatasetCollector/out/datasets/my_object2/color").glob("*.png"))),
    "frames_lines": len((ONEPOSE.parent / "OnePoseDatasetCollector/out/datasets/my_object2/Frames.txt").read_text().splitlines()) - 1,
    "arposes_lines": len((ONEPOSE.parent / "OnePoseDatasetCollector/out/datasets/my_object2/ARposes.txt").read_text().splitlines()) - 1,
}
result["test_coffee_test"] = {
    "color_full": len(list((ONEPOSE / "data/demo/test_coffee/test_coffee-test/color_full").glob("*.png"))),
    "color": len(list((ONEPOSE / "data/demo/test_coffee/test_coffee-test/color").glob("*.png")))
    if (ONEPOSE / "data/demo/test_coffee/test_coffee-test/color").exists() else 0,
    "poses": len(list((ONEPOSE / "data/demo/test_coffee/test_coffee-test/poses").glob("*.txt")))
    if (ONEPOSE / "data/demo/test_coffee/test_coffee-test/poses").exists() else 0,
    "pred_vis": len(list((ONEPOSE / "data/demo/test_coffee/test_coffee-test/pred_vis").glob("*"))),
}
result["test_coffee_annotate"] = {
    "color": len(list((ONEPOSE / "data/demo/test_coffee/test_coffee-annotate/color").glob("*.png"))),
}
result["sam3_local"] = {
    "rgb": len(list((ROOT / "sam3/images/rgb").glob("*.png"))),
    "masks": len(list((ROOT / "sam3/images/masks").glob("*.png*"))),
}

(OUT / "measurements.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(result, indent=2, ensure_ascii=False))
