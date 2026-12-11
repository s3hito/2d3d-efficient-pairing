# Efektívne párovanie 2D-3D lokálnych príznakov

**Diplomová práca**, FMFI UK Bratislava, odbor Umelá inteligencia
**Autor:** Vsevolod Donets
**Posledná aktualizácia:** december 2026

## O práci

Práca vychádza zo systému **OnePose**, ktorý odhaduje 6D polohu objektu (posun a rotáciu voči kamere) z jedinej snímky bez CAD modelu. Z krátkeho videa objektu vytvorí riedky 3D model a polohu na novej snímke určí z korešpondencií medzi lokálnymi príznakmi snímky a bodmi tohto modelu.

Hlavným cieľom je **zefektívniť párovanie 2D-3D** tak, že sa pôvodné kľúčové body a deskriptory (SuperPoint, SuperGlue) nahradia novými, ľahšími (XFeat). Aby sa to dalo overiť, práca najprv sprevádzkovala celý OnePose v súčasnom prostredí a nahradila jeho závislosť od aplikácie pre iOS (Apple ARKit): polohy kamier dodáva vlastný zberač dát s ArUco doskou a 3D modely vznikajú z rekonštrukcie v COLMAP-e a segmentačných masiek SAM3.

Výsledný systém má byť nasaditeľný v reálnom čase aj na bežnom hardvéri.

## Čo je hotové

| Oblasť | Výsledok |
|---|---|
| **Port OnePose** | Beží v Pythone 3.12 s PyTorch 2.13 a CUDA 13.0, vrátane rozšírenia DeepLM |
| **Vyhodnotenie** | Oficiálna vzorka (562 snímok): CMD 0,84 / 0,95 / 0,96 pri prahoch 1, 3 a 5 (cm, °) |
| **Zberač dát** | Nahrádza aplikáciu pre iOS: ArUco doska, kalibrácia kamery, export vo formáte OnePose |
| **Vlastné dáta** | `my_object2` (kanvička): 759 vzoriek z videa 3840×2160, z toho 126 testovacích; sada kávovej nádoby: 858 snímok |
| **3D modely bez ARKit** | COLMAP zaregistroval všetkých 858 snímok (171 065 bodov); masky SAM3 pre všetky snímky; filtrovanie maskami odstránilo 41,8 % bodov (zostalo 99 550) |
| **Výber párov snímok** | DINOv2: 4 331 párov namiesto 367 653 pri úplnom párovaní |

## Na čom sa pracuje

- Napojenie 3D modelu s maskami na anotácie pre inferenciu OnePose
- Nahradenie SuperPoint a SuperGlue príznakmi XFeat
- Prepracovanie textu práce (nová štruktúra: teória, dáta, tvorba 3D modelov, odhad polohy)

## Kalendár úloh

| Obdobie | Úloha | Stav |
|---|---|---|
| Feb 2026 | Štúdium lokálnych príznakov (SIFT, SuperPoint, LightGlue, XFeat) | ✅ Splnené |
| Feb 2026 | Prečítanie kľúčových článkov (OnePose, LightGlue, XFeat, COLMAP) | ✅ Splnené |
| Mar 2026 | Inštalácia COLMAP, prvé experimenty s rekonštrukciou budovy | ✅ Splnené |
| Mar 2026 | Integrácia SAM3, generovanie masiek textovými promptmi | ✅ Splnené |
| Apr 2026 | Experimenty: COLMAP s maskami a bez nich; objekt s odrazovým povrchom (kovová miska) | ✅ Splnené |
| Máj 2026 | Prvá verzia textu práce v LaTeX-u | ✅ Splnené |
| Aug 2026 | Port OnePose do súčasného prostredia (Python 3.12, PyTorch 2.13, CUDA 13.0, DeepLM) | ✅ Splnené |
| Aug 2026 | Vyhodnotenie OnePose na oficiálnej vzorke (CMD) | ✅ Splnené |
| Aug-Sep 2026 | Zberač dát s ArUco doskou, kalibrácia kamery, vlastná sada `my_object2` | ✅ Splnené |
| Sep-Nov 2026 | Tvorba 3D modelov bez ARKit: DINOv2 výber párov, COLMAP, masky SAM3 pre 858 snímok, filtrovanie bodov | ✅ Splnené |
| Nov-Dec 2026 | Preštruktúrovanie a prepisovanie textu práce | 🔄 Prebieha |
| Dec 2026-Jan 2027 | Napojenie 3D modelov z COLMAP-u a masiek na anotácie OnePose | 🔄 Rozpracované |
| Jan-Feb 2027 | Integrácia XFeat do OnePose namiesto SuperPoint a SuperGlue | 🔄 Plánované |
| Feb-Mar 2027 | Tréning párovacej siete na vlastných dátach | 🔄 Plánované |
| Mar-Apr 2027 | Kvantitatívna evaluácia (presnosť, spoľahlivosť, rýchlosť) | 🔄 Plánované |
| Apr-Máj 2027 | Finalizácia diplomovej práce a odovzdanie | 🔄 Plánované |

![](vis.gif)

## Kľúčové články

| Článok | Odkaz |
|---|---|
| Sun et al.: *OnePose: One-Shot Object Pose Estimation without CAD Models* (CVPR 2022) | [arXiv:2205.12257](https://arxiv.org/abs/2205.12257) |
| DeTone et al.: *SuperPoint: Self-Supervised Interest Point Detection and Description* | [arXiv:1712.07629](https://arxiv.org/abs/1712.07629) |
| Sarlin et al.: *SuperGlue: Learning Feature Matching with Graph Neural Networks* | [arXiv:1911.11763](https://arxiv.org/abs/1911.11763) |
| Lindenberger et al.: *LightGlue: Local Feature Matching at Light Speed* | [arXiv:2306.13643](https://arxiv.org/abs/2306.13643) |
| Potje et al.: *XFeat: Accelerated Features for Lightweight Image Matching* | [arXiv:2404.19174](https://arxiv.org/abs/2404.19174) |
| Schönberger, Frahm: *Structure-from-Motion Revisited* (COLMAP) | [colmap.github.io](https://colmap.github.io/) |
| Oquab et al.: *DINOv2: Learning Robust Visual Features without Supervision* | [arXiv:2304.07193](https://arxiv.org/abs/2304.07193) |
| Nordström et al.: *LoMa: Local Feature Matching Revisited* | [arXiv:2604.04931](https://arxiv.org/abs/2604.04931) |
