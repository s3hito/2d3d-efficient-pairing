"""Generate the figures used in thesis_draft/chapters.

    conda activate onepose312
    python thesis_draft/scripts/figures.py

Everything is rendered headlessly (matplotlib Agg, OpenCV) and written to
thesis_draft/figures/.  Inputs are read-only.
"""
import os
from collections import defaultdict
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pycolmap

ROOT = Path(__file__).resolve().parents[2]
ONEPOSE = ROOT / "OnePose"
FIG = ROOT / "thesis_draft" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

COL = ONEPOSE / "data/demo/coffee_mask/coffee_mask-annotate/color"
MSK = ONEPOSE / "data/demo/coffee_mask/coffee_mask-annotate/masks"


def read_img(name, max_w=640):
    im = cv2.imread(str(COL / name), cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    if w > max_w:
        s = max_w / w
        im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def read_mask(name, max_w=640):
    m = cv2.imread(str(MSK / name), cv2.IMREAD_GRAYSCALE)
    h, w = m.shape
    if w > max_w:
        s = max_w / w
        m = cv2.resize(m, (int(w * s), int(h * s)), interpolation=cv2.INTER_NEAREST)
    return m


# ---------------------------------------------------------------------------
# Fig 1: masks + overlay (including the empty mask 128.png and the largest)
# ---------------------------------------------------------------------------
frames = ["0.png", "128.png", "400.png", "857.png"]
fig, axes = plt.subplots(2, 4, figsize=(13, 7))
for j, name in enumerate(frames):
    img = read_img(name)
    m = read_mask(name)
    over = img.copy()
    over[m == 1] = (0.55 * over[m == 1] + 0.45 * np.array([255, 60, 60])).astype(np.uint8)
    axes[0, j].imshow(img)
    axes[0, j].set_title(f"snímka {name}", fontsize=9)
    axes[1, j].imshow(over)
    frac = (m == 1).mean() * 100
    axes[1, j].set_title(f"maska, {frac:.1f} % pixlov", fontsize=9)
    for ax in (axes[0, j], axes[1, j]):
        ax.axis("off")
fig.tight_layout()
fig.savefig(FIG / "mask_quality.png", dpi=150)
plt.close(fig)

# mask-area histogram
areas = []
for p in sorted(MSK.glob("*.png")):
    m = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    areas.append((m == 1).mean() * 100)
fig, ax = plt.subplots(figsize=(6, 3))
ax.hist(areas, bins=40, color="#4a6fa5")
ax.set_xlabel("podiel pixlov masky z plochy snímky [%]")
ax.set_ylabel("počet snímok")
ax.set_title("Rozdelenie plochy masiek (858 snímok)")
fig.tight_layout()
fig.savefig(FIG / "mask_area_hist.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 2: DINOv2 retrieval grid
# ---------------------------------------------------------------------------
pairs_lines = (ONEPOSE / "data/demo/coffee_mask/sfm_model/pairs.txt").read_text().strip().splitlines()
blocks = []
cur_i, cur = None, []
for line in pairs_lines:
    i, j = line.split()
    if i != cur_i:
        if cur:
            blocks.append((cur_i, cur))
        cur_i, cur = i, []
    cur.append(j)
if cur:
    blocks.append((cur_i, cur))
by_i = dict(blocks)
queries = [q for q, _ in blocks if len(_) >= 6]
query_names = [queries[0]] + [queries[len(queries) // 3], queries[2 * len(queries) // 3], queries[-1]]
fig, axes = plt.subplots(4, 7, figsize=(15, 9))
for r, q in enumerate(query_names):
    axes[r, 0].imshow(read_img(q, max_w=320))
    axes[r, 0].set_title(f"dotaz {q}\n(top-6 susedia)", fontsize=8)
    axes[r, 0].axis("off")
    neigh = by_i.get(q, [])[:6]
    for c in range(6):
        ax = axes[r, c + 1]
        if c < len(neigh):
            ax.imshow(read_img(neigh[c], max_w=320))
            gap = abs(int(q.split(".")[0]) - int(neigh[c].split(".")[0]))
            ax.set_title(f"{neigh[c]}\nΔ={gap}", fontsize=8)
        ax.axis("off")
fig.tight_layout()
fig.savefig(FIG / "dino_retrieval.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 3: pair-count comparison
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.5, 3.4))
labels = ["úplné\n(858 snímok)", "DINOv2 top-10\n(858 snímok)",
          "úplné\n(172 snímok)", "co-visibility\n(172 snímok)"]
vals = [367653, 4331, 14706, 860]
colors = ["#b0b0b0", "#4a6fa5", "#d8d8d8", "#8fae8b"]
bars = ax.bar(range(4), vals, color=colors)
ax.set_yscale("log")
ax.set_ylabel("počet párov (log mierka)")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v * 1.15, str(v), ha="center", fontsize=9)
ax.set_xticks(range(4))
ax.set_xticklabels(labels, fontsize=8)
ax.set_title("Počet párov potrebných pre SfM")
fig.tight_layout()
fig.savefig(FIG / "pair_counts.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 3b: distribution of frame-index gaps of the DINOv2 pairs
# ---------------------------------------------------------------------------
gaps = []
for line in pairs_lines:
    i, j = line.split()
    gaps.append(abs(int(i.split(".")[0]) - int(j.split(".")[0])))
gaps = np.array(gaps)
fig, ax = plt.subplots(figsize=(6.5, 3.2))
ax.hist(gaps, bins=80, color="#4a6fa5")
ax.axvline(np.median(gaps), color="#b0413e", linewidth=1.2,
           label=f"medián = {np.median(gaps):.0f}")
ax.set_xlabel("rozdiel indexov snímok v páre")
ax.set_ylabel("počet párov")
ax.set_title(f"Rozdelenie párov DINOv2 podľa vzdialenosti snímok ({len(gaps)} párov)")
ax.legend()
ax.set_xlim(0, 200)
fig.tight_layout()
fig.savefig(FIG / "pair_gap_hist.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 3c: how many points survive under different inside-mask rules
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.5, 3.2))
rule_labels = ["bez filtra", "aspoň raz\n(aktuálne)", "väčšina\nprojekcií", "vždy\n(vo všetkých)"]
rule_vals = [99550, 99550, 94982, 80074]
bars = ax.bar(range(4), rule_vals, color=["#8c8c8c", "#4a6fa5", "#8fae8b", "#b0413e"])
for b, v in zip(bars, rule_vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 1800, str(v), ha="center", fontsize=9)
ax.set_ylim(0, 110000)
ax.set_ylabel("počet 3D bodov")
ax.set_xticks(range(4))
ax.set_xticklabels(rule_labels, fontsize=8)
ax.set_title("Počet zachovaných 3D bodov podľa pravidla masky")
fig.tight_layout()
fig.savefig(FIG / "mask_rule_counts.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 4: raw reconstruction vs. majority-inside subset
# ---------------------------------------------------------------------------
rec = pycolmap.Reconstruction(str(ONEPOSE / "data/demo/coffee_mask/sfm_model/0"))
inside = defaultdict(int)
total = defaultdict(int)
for image_id, im in rec.images.items():
    m = cv2.imread(str(MSK / im.name.lower()), cv2.IMREAD_GRAYSCALE)
    h, w = m.shape
    for p in im.points2D:
        if not p.has_point3D():
            continue
        x, y = np.array(p.xy, dtype=int)
        total[p.point3D_id] += 1
        if 0 <= y < h and 0 <= x < w and m[y, x] == 1:
            inside[p.point3D_id] += 1
ids = np.array(list(rec.points3D.keys()))
xyz = np.array([rec.points3D[int(i)].xyz for i in ids])
frac = np.array([inside[int(i)] / total[int(i)] for i in ids])
majority = frac > 0.5
rng = np.random.default_rng(0)
sel = rng.choice(len(xyz), size=min(30000, len(xyz)), replace=False)

def panel(ax, pts, title, axis):
    idx = rng.choice(len(pts), size=min(30000, len(pts)), replace=False)
    ax.scatter(pts[idx, axis[0]], pts[idx, axis[1]], s=0.3, c=pts[idx, 2],
               cmap="viridis", alpha=0.5, linewidths=0)
    ax.set_title(title, fontsize=9)
    ax.set_aspect("equal", adjustable="datalim")
    ax.tick_params(labelsize=6)

fig, axes = plt.subplots(2, 2, figsize=(9, 8))
panel(axes[0, 0], xyz, f"všetky body ({len(xyz)}) – pohľad zhora", (0, 1))
panel(axes[0, 1], xyz[majority], f"body s väčšinou projekcií v maske ({majority.sum()}) – zhora", (0, 1))
panel(axes[1, 0], xyz, "všetky body – pohľad zboku", (0, 2))
panel(axes[1, 1], xyz[majority], "väčšina v maske – zboku", (0, 2))
fig.tight_layout()
fig.savefig(FIG / "pointcloud_mask.png", dpi=150)
plt.close(fig)

print("figures written to", FIG)
