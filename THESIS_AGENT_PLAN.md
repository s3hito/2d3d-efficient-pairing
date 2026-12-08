# Agent briefing: draft the diploma-thesis text for the summer-2026 work

Thesis: **Efektívne párovanie 2D-3D lokálnych príznakov** (MSc, FMFI UK Bratislava, author Vsevolod Donets).
Topic: modernizing and making more efficient the **OnePose** one-shot 6D object pose pipeline (no CAD models, no Apple ARKit dependency).
Deadline context: online evaluation of *Projektový seminár 2* on **11 Dec 2026** (MS Teams). Work is time-boxed; see §10.

You will (1) audit the repository in detail, (2) verify the author's project overview against the real code, (3) optionally collect a few measurable facts, and (4) write the **new and changed parts** of the thesis in **Slovak**, as LaTeX that drops into the existing `main.tex`.

---

## 0. Inputs and outputs

**Inputs (ask the author to place them in the workspace if missing)**
- Repo root `2d3d-efficient-pairing/` with nested repos `OnePose/`, `sam3/`, `OnePoseDatasetCollector/`, `colmap/`.
- `PROJECT_OVERVIEW_SUMMER_2026.md`: the author's reconstruction of the summer work. **Partly stale** (see §3).
- `main.tex` (+ `literatura.bib`, `images/`): the first version of the thesis from last semester. Slovak, `report` class, `babel[slovak]`, `biblatex` (numeric, biber), 12 pt, 1.5 spacing.

**Outputs (create under `thesis_draft/`, never modify repo source code)**
```
thesis_draft/
  audit/            # Phase A/B notes (English, terse, with file:line evidence)
  chapters/         # new/changed chapters as separate .tex files (Slovak)
  figures/          # generated figures + the scripts that produced them
  tables/           # generated .tex tables + the scripts/commands that produced them
  patches/          # proposed edits to existing main.tex text (diff-style, not applied)
  literatura_additions.bib
  TODO.md           # every gap, open question, unverified claim
  main_draft.tex    # main.tex with \input{} of the new chapters; must compile
```

---

## 1. Hard rules

1. **No invented facts or numbers.** Every technical statement must be traceable to code, a config, a log, a commit, or a measurement you ran. If you cannot verify it, write `\todo{...}` in the text and add it to `TODO.md`. Never present an estimate as a measurement.
2. **Code is the source of truth, not the overview.** Where they disagree, trust the code and list the discrepancy in `audit/discrepancies.md`.
3. **Be honest about unfinished work.** The mask-based branch is a prototype. Write it as such ("prototyp", "zatiaľ nedokončené"), and put limitations into the discussion chapter instead of hiding them.
4. **Language/style:** Slovak, formal academic register, third person or impersonal ("bolo implementované", "v práci sa použil"), matching `main.tex`. No marketing tone. Keep terminology consistent with the existing text (e.g. *lokálne príznaky*, *mračno bodov*, *párovanie 2D-3D*). Keep English terms in italics on first use where no good Slovak term exists.
5. **Citations:** use `\cite{key}`. Reuse existing keys from `literatura.bib`. For new sources, add BibTeX to `literatura_additions.bib` **only after verifying** authors/year/venue/URL via the web (no entries from memory). Cite software repos (OnePose, DINOv2, SAM3, pycolmap/COLMAP, OnePoseDatasetCollector) properly.
6. **Don't rewrite old prose** except where it is now wrong or contradicts the work (§7). Put those changes in `patches/`, don't apply them.
7. **AI disclosure:** the course requires AI tool usage to be cited in the bibliography (UK rector's directive on AI tools). Add a draft entry/section for the AI tools used in writing this text, and tell the author this must be reviewed and filed by them. The existing bib already contains a `NotebookLM` entry; keep that pattern.
8. Anything long-running or GPU-heavy (Phase C) needs the author's go-ahead. Read-only inspection does not.

---

## 2. What the course requires (so the text is shaped correctly)

Thesis core should contain: (a) state of the art, (b) goal, (c) methodology, (d) software design, (e) research/results with graphs, figures, examples, (f) interpretation and discussion "when your method works and when it doesn't", (g) a **1-page manual**. Final length 50-70 normostrán (90 000-126 000 characters).

For *this* stage the author must show: a coherent chapter of **≥15 pages** in LaTeX (agreed with the supervisor), the **names of all chapters**, a drafted chapter titled roughly "Výskum"/research, front matter + abstracts + bibliography (per standard), an implementation producing **reasonable results**, ≥3 key papers the author can discuss, and a project web page.

Your scope is mainly the ≥15-page core chapter(s) and the supporting changes. Front matter is secondary (§8).

Rough size target for the new text: ~45-60k characters of Slovak prose (excluding LaTeX markup), i.e. well over 15 pages at 12 pt / 1.5 spacing. The current `main.tex` is only ~22k characters in total, so expect to write several times more than exists.

---

## 3. Known staleness in the overview (verify, don't copy)

The author says the overview is outdated on these points; confirm against the repo:
- DINOv2 `DataLoader` `shuffle` is now `False` (overview says `True` and calls it a critical bug). Check whether `batch_size` is now passed through as well.
- SAM3 masks now exist for **all 858 images** (overview says 10). Check `sam3/images/masks/` and what `OnePose/data/demo/coffee_mask/` (or any successor folder) contains now; the overview's "10 images / 45 pairs / 30 KB `points3D.bin`" numbers probably no longer describe the current state.
- `inference.py` vs `inference_demo.py` are **not duplicates**: `inference.py` is for evaluation when ground truth exists; `inference_demo.py` is for inference without ground truth.

Also treat these overview statements with suspicion: the timeline is **not in chronological order** (9 Aug appears after 17 Aug), so rebuild the real chronology from `git log --date=iso` in each nested repo.

---

## 4. Phase A: repository audit

Create `audit/` notes. Work per component; for each, record: purpose, files (with line refs), what was changed vs. upstream, why (commit messages, notes), inputs/outputs, parameters/defaults, and anything surprising.

**Baseline for "what changed":** upstream OnePose is `zju3dv/OnePose`. In `OnePose/`, use the first import commit (`cffe7e8`, "initial import") as the baseline and diff against `HEAD`. Note that `OnePose/.gitignore` ignores `src/`, so **new files under `src/` are invisible to `git status`/`git diff`**; read them directly:
- `src/sfm/colmap_reconstruction.py`
- `src/sfm/dino_extractor.py`
- `src/sfm/transforms.py`
Also check `git status --ignored` and `git ls-files src` to find any other modified-but-ignored sources. The root repo only has ~7 commits and mostly records gitlinks, so real history is in the nested repos.

Useful commands (adapt as needed):
```bash
git -C OnePose log --date=iso --format='%h %ad %s' --reverse
git -C OnePose diff --stat cffe7e8..HEAD
git -C OnePose diff cffe7e8..HEAD -- . ':!requirements_locked.txt'
git -C OnePose status --ignored --short src
git -C sam3 log --date=iso --oneline -5 && git -C sam3 status --short | head -50
git -C OnePoseDatasetCollector log --date=iso --oneline && git -C OnePoseDatasetCollector status --short
python _inspect_notebooks.py sam3/auth.ipynb sam3/tmp.ipynb colmap/tmp.ipynb
grep -rn -i "xfeat" --include=*.py --include=*.yaml --include=*.toml --include=*.md .
```

### A1. Environment / packaging (OnePose)
Python 3.7→3.12 port: `pyproject.toml`, `requirements_locked.txt`, versions of torch/torchvision/CUDA/OpenCV/Wis3D (**read the real versions, don't copy from the overview**), the editable-install quirk, `opencv-python` vs `-headless`, undeclared `pycolmap`. Build a table **file | problem | fix | commit** for every compatibility fix (colormap API, `tostring→tobytes`, `grid_sample align_corners`, `map_location`, `weights_only=False`, Qt/headless, empty `points_idxs` handling, etc.). Record the hardware/OS actually used (existing text says laptop, 16 GB RAM, GTX 1660, i5-9300H; overview mentions Windows/WSL; **confirm it is still accurate** and escalate if you can't).

### A2. Data layout and configuration (OnePose)
Hydra-based `parse_scanned_data.py`, removal of the `poses_ba`/`intrin_ba` symlink workaround and the change in `src/utils/path_utils.py`, new SfM output location, new configs (`custom_object.yaml`, `sfm_spp_spg_*`, `test_coffee.yaml`), the new `sfm.use_sam3_masks` flag in `configs/config.yaml`, and the helper scripts in `scripts/` (which are partly stale: note it, don't document broken commands in the manual).

### A3. Custom data collection (`OnePoseDatasetCollector/`)
Calibration (`calib/calib.py`; intrinsics file), `detect_arucoboard_video.py` (video input, stepping, `--auto` mode, fixes of upstream bugs, ARKit-style export: `Frames.txt`, `ARposes.txt`, `Box.txt`, `Frames.m4v`). **Extract the coordinate-frame math from the code** (`T_cw`, `T_wc`, `T_oc`, the `diag(1,-1,-1)` flip between OpenCV and ARKit conventions) so it can be written as correct equations. Record the board layout/parameters, box size, number of frames/samples, output format. Check the calibration-resolution vs video-resolution consistency (overview flags a risk); report the facts, don't speculate.

### A4. SAM3 mask generation (`sam3/`)
`auth.ipynb`: model/config used, text prompt, precision/autocast, input/output paths, mask file format (0/1 vs 0/255), naming (`<img>.png.png`), the `mask.T` transposition seen in `tmp.ipynb` and why it is needed. Count frames and masks actually present now. Note SAM3 itself was not modified (only the notebooks).

### A5. DINOv2 pair selection (`OnePose`)
`dino_extractor.py`, `transforms.py`, `pairs_from_poses.py::pairs_from_retrieval` and the dispatch in `covis_from_pose`. Record: model variant, which token is used, preprocessing (resize/crop sizes and what that does to full-resolution non-square frames; note if the center crop can cut off parts of the view), normalization, similarity, top-k value and where it is configured, output format (`pairs.txt`), device/memory handling. Compare with the original co-visibility logic (what it needed: known poses, how it chose pairs, `pairs-covis10.txt`).

### A6. pycolmap reconstruction + mask filtering (`OnePose/run.py`, `colmap_reconstruction.py`)
Exact steps and parameters of `pycolmap` extraction/matching/incremental mapping; camera model; matcher; how the pairs are imported; where the model is written. Then the mask filter: `get_ponits_ids_outside_mask` and the `postprocess` mask branch. **Verify the polarity and exact rule** (which points are deleted: never inside any mask? inside no mask in the majority of views?), **the observation-to-pixel indexing and the x/y vs row/col order**, mask/image resolution handling, and that the function name matches its behaviour. The prototype in `colmap/tmp.ipynb` is described as keeping points that were *never* inside a mask, while the overview says the OnePose version deletes points never inside the mask; these cannot both be right. Report which is true for each and whether either looks like a bug.
Also determine: **does the mask branch produce metric scale?** Known-pose triangulation inherits ARKit's metric scale; incremental SfM does not. Find out what the code does about scale (nothing / ArUco / box size) and whether the downstream OnePose stages (3D box filtering, PnP, evaluation) depend on it. This is a likely source of the `nan` evaluation and is important for the discussion. User assumption: Evalution is probably caused by the fact that test_coffee does not have a groud truth labels and can only be used in inrence in oppose to matchafranzzi box.  

### A7. Downstream integration and results
What the mask branch stops producing (feature file, `anno/*`), and the exact missing code path (`feature_process.get_kpt_ann(...)`). State of `inference.py`/`inference_demo.py`/`feature_matching_object_detector.py`, `test_coffee` outputs, evaluation outputs (`runs/eval/...`). **Read-only investigation** of why `test_coffee` evaluation gives `nan` (GT poses present? `GT_present: False` in config? empty `Initialization.txt`? empty inlier lists?). Report the cause if determinable; do not fix it here.

### A8. XFeat and anything else promised
The thesis plan promised XFeat integration. `grep` for it. If there is no code, say so plainly in `audit/` and `TODO.md`; the text must not claim it was done.

---

## 5. Phase B: discrepancy and claims register

Produce `audit/discrepancies.md`: a table **claim (source) | verdict (confirmed / wrong / stale / unverifiable) | evidence**. Must include at least the items in §3, A6 polarity, A6 scale, A3 resolution, A8, versions/hardware, and every number you plan to quote in the thesis.

---

## 6. Phase C: evidence collection (optional, time-boxed, needs the author's OK)

The thesis claims *efficiency*, and the overview itself says this is not measured yet. Collect what is cheap and honest, each with the exact command and raw output saved under `tables/`:

1. **Pair counts** for the same image set: exhaustive N(N-1)/2, original pose co-visibility (`pairs-covis10.txt`, count lines), DINOv2 top-k (count lines in `pairs.txt`).
2. **Timings** (wall-clock) for DINOv2 embedding extraction, matching, and reconstruction where logs exist (`run.log`, matching logs); if no logs, only measure with permission.
3. **Reconstruction statistics** from the COLMAP models: #registered images, #3D points before/after mask filtering, mean track length (`pycolmap` read-only scripts).
4. **Retrieval sanity check:** for a sample of images, show query + top-k retrieved images as a figure (confirms the shuffle fix works).
5. **Mask quality figure:** several image/mask overlays, plus one bad case if one exists.
6. **Baseline numbers:** CMD 1/3/5 on the official sample (from the eval file; verify it exists and matches the overview) and the `test_coffee` status.
7. Point-cloud screenshots/PLY renders before vs. after filtering, if they can be generated headlessly.

If a measurement can't be made, leave an explicit placeholder table with `\todo{}` rather than filling it.

---

## 7. Phase D: writing plan (Slovak)

Write each chapter as its own file. Suggested chapter list (also serves as the "names of all chapters" the course asks for; put the final list in `thesis_draft/CHAPTER_LIST.md`, Slovak + English):

1. **Úvod** (small update: motivation, efficiency angle)
2. **Súčasný stav problematiky** (existing text kept; add the missing subsections below)
3. **Cieľ práce a metodika** (new)
4. **Návrh a implementácia riešenia** (core, aim ≥15 pages)
5. **Experimenty a výsledky** (existing experiments reorganised + new)
6. **Diskusia: kedy metóda funguje a kedy nie** (new)
7. **Záver a ďalšia práca** (replaces "Plán ďalšej práce")
- Prílohy: **A. Stručný návod (1 strana)**, **B. Použitie nástrojov UI**

### Ch. 2 additions (3-5 pages total, only what the new work needs)
- Odhad 6D polohy objektu bez CAD modelu: OnePose and its dependence on ARKit poses/box (builds on the existing OnePose section; verify related-work claims such as OnePose++ against sources before citing).
- Vyhľadávanie obrázkov a globálne deskriptory: why global embeddings can choose image pairs; DINOv2 (self-supervised ViT features, registers variant used in the repo); contrast with exhaustive and pose-based pairing.
- Párovanie 2D-3D: expand the single existing paragraph (hloc-style pipelines: SfM model with averaged descriptors, SuperGlue/GATs matching, PnP+RANSAC).
- Kalibrácia kamery a ArUco značky (short): pinhole model, chessboard calibration, ArUco board pose via PnP.

### Ch. 3: Cieľ a metodika (1.5-2 pages)
Rewrite goals to match reality: (i) make OnePose runnable in a modern environment, (ii) remove the ARKit dependence for data capture and for SfM, (iii) reduce matching cost via global-descriptor pair selection, (iv) object-centric 3D models via SAM3 masks, (v) evaluate. Describe methodology: datasets (official sample, `test_coffee`, own ArUco-captured objects), metrics (CMD 1/3/5 cm·deg, pair count, time, point counts), hardware. State which goals are only partially met, based on the audit.

### Ch. 4: Návrh a implementácia (sections; each: motivation → design → implementation details → code/pseudocode/figure → limitations)
- 4.1 **Východisková pipeline OnePose, ako je implementovaná v repozitári**: 4 stages (parse → SfM with known poses → postprocess into annotations → inference), with module names and data formats. Figure: pipeline diagram (TikZ) with the modified stages marked.
- 4.2 **Modernizácia prostredia**: the compatibility table from A1; packaging; reproducibility; what remains inconsistent.
- 4.3 **Reorganizácia dátovej štruktúry a konfigurácie**: Hydra, new paths, removal of the symlink workaround, configs for custom objects. Before/after directory tree.
- 4.4 **Zber vlastných dát pomocou ArUco dosky**: calibration, board, pose pipeline, ARKit-compatible export, coordinate-frame equations (derived from the code), format of the generated files, stats of produced datasets, upstream bugs fixed.
- 4.5 **Generovanie masiek objektov (SAM3)**: prompt-based, per-frame, format conventions, scale of the run (frames/masks).
- 4.6 **Výber párov obrázkov pomocou DINOv2**: algorithm with pseudocode, complexity (N² vs. N·k), design choices, the shuffle/ordering pitfall (short lessons-learned paragraph is fine and honest), limitations of global descriptors (see Ch. 6).
- 4.7 **Rekonštrukcia pomocou pycolmap bez známych póz**: replaced stage, parameters, difference from known-pose triangulation, **scale ambiguity** (from A6).
- 4.8 **Filtrovanie 3D bodov segmentačnými maskami**: algorithm exactly as verified, pseudocode, why masks are applied after SfM (reuse and cite the thesis' own Experiment 3 reasoning), edge cases (mask format, resolution).
- 4.9 **Súčasný stav integrácie**: what is complete, what is missing (anno generation), and the concrete design for finishing it.

### Ch. 5: Experimenty a výsledky
Reorganise the existing four experiments (building masks, building COLMAP with masks, textureless bowl, OnePose run) with minimal edits, and add: baseline OnePose results (CMD table), `test_coffee` run (what ran, what evaluation returned and the verified reason), pair-count / timing / reconstruction-statistics tables from Phase C, retrieval and mask figures. Every table gets a caption stating data, k, hardware, and command/config used.

### Ch. 6: Diskusia
Interpretation of results and an explicit "works / doesn't work" analysis. Seed topics to check against the audit (include only those the evidence supports): textureless/reflective objects; scale ambiguity without ARKit; global descriptors reward semantic similarity, not geometric overlap, and a 224 px center crop may discard parts of a full frame; masks applied after SfM leave background features in matching; the keep/delete rule's sensitivity to single wrong matches; resolution mismatch between the 512×512 crops pipeline and full-frame mask experiment; calibration/resolution risk for the collector; unfinished 2D-3D annotation step; XFeat not yet integrated (if confirmed).

### Ch. 7: Záver a ďalšia práca
Short, honest summary; the next-step list should follow from the audit (finish mask→annotation path, fix evaluation, scale recovery, quantitative efficiency study, XFeat/LightGlue integration if still in scope).

### Appendix A: Stručný návod (exactly one page)
Environment setup, data layout, and the **commands that actually work** (verify against configs; the overview's `scripts/*.sh` are partly broken). Cover the normal pipeline and the mask branch separately, plus the collector command.

---

## 8. Phase E: patches and wrapper material

- `patches/`: list every sentence/section of the existing `main.tex` that is now inaccurate (goals, "Plán ďalšej práce", the "Výsledky a zistenia" claims such as SAM3 "fully replacing" ARKit, which the evidence may not support; the Experiment 4 text on OnePose; the numbering mismatch where "Experiment 4" is cited for COLMAP testing). Proposed replacement text for each; don't apply.
- Draft **abstracts** (SK + EN) and keywords from the final text; leave the official assignment (*zadanie*), declaration and acknowledgements as author-provided placeholders.
- Make sure the bibliography has ≥3 solid key papers the author can discuss (OnePose, DINOv2, SAM3 or SuperPoint/SuperGlue/COLMAP). For each, add a 5-line plain-language summary to `TODO.md` under "Oral defence prep" (problem, idea, result, limitation, how it's used in this thesis).

---

## 9. Phase F: build and QA

- `main_draft.tex` compiles with the existing preamble (add only needed packages, e.g. `listings`, `tikz`, `algorithm2e`/`algpseudocode`, and say which). Check `latexmk -pdf` + `biber`, no undefined refs/cites, no overfull boxes beyond trivial.
- Check each figure/table is referenced in the text; captions in Slovak.
- Do a Slovak language pass (diacritics, consistent terms). The existing text has typos; don't silently propagate them into new text.
- Final cross-check: every number in the text appears in `audit/discrepancies.md` as *confirmed*, or is marked `\todo`.
- Page count of the core chapters; report it.

---

## 10. Priorities if time runs out (deadline 11 Dec)

1. Phase A (A1-A7) and `discrepancies.md`: nothing can be written reliably without it.
2. Ch. 4 (4.1-4.8) with verified content, then Ch. 3 and Ch. 5 with whatever Phase C evidence exists.
3. Ch. 6 and Ch. 7.
4. Patches, abstracts, appendix manual, remaining Ch. 2 additions.
5. Polish.

## 11. Escalate to the author instead of guessing

- Is XFeat still in scope for the thesis, or replaced by the DINOv2/mask direction? (No XFeat code in the overview.)
- Hardware/OS used for the final experiments, and permission to run anything GPU-heavy.
- Whether the supervisor-agreed "research chapter" is the implementation chapter (Ch. 4) or the results chapter (Ch. 5).
- Whether `my_object2` (ArUco dataset) was ever run through OnePose after August.
- Whether the root repo / nested repos' final state is what the text should describe, or whether there is unpushed work elsewhere.
