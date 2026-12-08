# Audit A4 — SAM3 masks (`sam3/`)

## What was run

- Code in `sam3/masks_vanilla.ipynb` (the working copy of `auth.ipynb` was
  deleted from the working tree; only `masks_vanilla.ipynb` survives).
- `build_sam3_image_model()` + `Sam3Processor`; device = CUDA; inference inside
  `torch.autocast("cuda")` (bfloat16 autocast is implicit, not spelled out).
- Text prompt: **`"Coffee jar"`** (cell 14).
- Input: `/content/images/color_full/*.png` (Colab), 858 frames extracted from
  the coffee video.
- Output: one mask per frame, written with `cv2.imwrite` as
  `<image_name>` (on Colab this produced `<frame>.png.png`; the copies used by
  OnePose are renamed to `<frame>.png`).
- Mask construction: all returned instance masks are summed into an `int32`
  buffer and clipped to `[0,1]` (cell 14). Result: binary **0/1**, `1 = object`.
  Verified on a local mask: `np.unique = [0,1]`, `mean ≈ 0.10`.

## Current state of the data

| location | frames | masks |
|---|---|---|
| `sam3/images/rgb/` | 858 | — |
| `sam3/images/masks/` | — | **10** (old subset: 117, 164, 38, 58, 637, 744, 748, 828, 850, 852 + `.png.png` suffix) |
| `OnePose/data/demo/coffee_mask/coffee_mask-annotate/color/` | 858 | — |
| `OnePose/data/demo/coffee_mask/coffee_mask-annotate/masks/` | — | **858**, named `<frame>.png` |

The 858 masks are therefore present in OnePose, although `sam3/images/masks/`
still contains only the original 10. The overview's "10 masks" statement is stale.

## Measured mask quality

- Mean mask area 9.90 % of the frame; median 10.11 %; max 16.25 % (`857.png`);
  **min 0.00 % (`128.png`)** — an empty mask, i.e. a SAM3 miss on that frame.
- Overlay check (figure `figures/mask_quality.png`) shows correct alignment;
  the jar is covered, the table/background is not.
- Masks are 1440×1920 and are stored in the same orientation as the images
  (`masks/0.png` shape `(1920,1440)`), so no transpose is needed in the
  OnePose path. `sam3/tmp.ipynb` transposes (`mask.T`) only for its own
  visualisation.
- Resolution matches the reconstruction images because the mask branch uses the
  full-resolution `coffee_mask-annotate/color/` (1440×1920), not 512 crops.

## Not done

- No batch/automation script: the notebook is a Colab loop.
- No handling of empty masks; the pipeline treats them as "nothing inside",
  which is harmless for the current permissive ("at least once") rule but
  wrong for a stricter "always inside" rule.
