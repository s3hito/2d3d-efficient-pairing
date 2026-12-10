"""Generate the figures used in thesis_draft/chapters.

    conda activate onepose312
    python thesis_draft/scripts/figures.py

Everything is rendered headlessly (matplotlib Agg, OpenCV) and written to
thesis_draft/figures/.  Inputs are read-only.
"""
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

# ---------------------------------------------------------------------------
# Fig 2: distribution of frame-index gaps of the DINOv2 pairs
# ---------------------------------------------------------------------------
pairs_lines = (ONEPOSE / "data/demo/coffee_mask/sfm_model/pairs.txt").read_text().strip().splitlines()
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
rule_vals = [171065, 99550, 94982, 80074]
bars = ax.bar(range(4), rule_vals, color=["#8c8c8c", "#4a6fa5", "#8fae8b", "#b0413e"])
for b, v in zip(bars, rule_vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 3000, str(v), ha="center", fontsize=9)
ax.set_ylim(0, 190000)
ax.set_ylabel("počet 3D bodov")
ax.set_xticks(range(4))
ax.set_xticklabels(rule_labels, fontsize=8)
ax.set_title("Počet zachovaných 3D bodov podľa pravidla masky")
fig.tight_layout()
fig.savefig(FIG / "mask_rule_counts.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------------------
# Fig 4: raw reconstruction vs. mask-filtered reconstruction
# ---------------------------------------------------------------------------
raw = pycolmap.Reconstruction(str(ONEPOSE / "data/demo/coffee_mask/sfm_model/raw"))
filt = pycolmap.Reconstruction(str(ONEPOSE / "data/demo/coffee_mask/sfm_model/0"))
raw_pts = list(raw.points3D.values())
filt_pts = list(filt.points3D.values())

raw_xyz = np.array([p.xyz for p in raw_pts])
raw_rgb = np.clip(np.array([p.color for p in raw_pts], dtype=np.float32) / 255.0, 0.0, 1.0)

filt_xyz = np.array([p.xyz for p in filt_pts])
filt_rgb = np.clip(np.array([p.color for p in filt_pts], dtype=np.float32) / 255.0, 0.0, 1.0)


def panel(ax, xyz, rgb, title, dims, max_points=50000, rng=None):
    if len(xyz) == 0:
        ax.set_title(title)
        return

    if rng is not None and len(xyz) > max_points:
        idx = rng.choice(len(xyz), size=max_points, replace=False)
        xyz = xyz[idx]
        rgb = rgb[idx]

    d0, d1 = dims
    ax.scatter(xyz[:, d0], xyz[:, d1], c=rgb, s=1.5, linewidths=0, alpha=0.85)
    ax.set_title(title)
    ax.set_aspect("equal", adjustable="datalim")


rng = np.random.default_rng(0)
fig, axes = plt.subplots(2, 2, figsize=(9, 8))

panel(axes[0, 0], raw_xyz, raw_rgb, f"pred filtrovaním ({len(raw_xyz)}) – zhora", (0, 1), rng=rng)
panel(axes[0, 1], filt_xyz, filt_rgb, f"po filtrovaní ({len(filt_xyz)}) – zhora", (0, 1), rng=rng)
panel(axes[1, 0], raw_xyz, raw_rgb, "pred filtrovaním – zboku", (0, 2), rng=rng)
panel(axes[1, 1], filt_xyz, filt_rgb, "po filtrovaní – zboku", (0, 2), rng=rng)

fig.tight_layout()
fig.savefig(FIG / "pointcloud_mask.png", dpi=150)
plt.close(fig)
print("figures written to", FIG)
