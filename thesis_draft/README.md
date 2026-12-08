# Thesis draft — summer 2026

Návrh nových a zmenených častí diplomovej práce v slovenčine. Vychádza
z repozitára `2d3d-efficient-pairing` a z auditu v `audit/`.

## Štruktúra

```
thesis_draft/
  audit/                  # audit repozitára, dôkazy, discrepancies.md
  chapters/               # kapitoly a prílohy (.tex)
  figures/                # nové obrázky + scripts/figures.py
  tables/                 # nové tabuľky + measurements.json
  patches/                # návrhy zmien pôvodného main.txt (neaplikované)
  scripts/                # measure.py, figures.py (iba na čítanie)
  literatura_additions.bib
  main_draft.tex          # hlavný súbor
  TODO.md                 # otvorené úlohy a neoverené tvrdenia
  CHAPTER_LIST.md         # zoznam kapitol SK/EN
```

## Kompilácia

Vyžaduje TeX Live s `pdflatex`, `biber`, `biblatex`, `tikz`,
`algorithm`/`algpseudocode`, `booktabs`. Z adresára `thesis_draft/`:

```bash
pdflatex main_draft
biber main_draft
pdflatex main_draft
pdflatex main_draft
```

`main_draft.tex` očakáva:

- `../literatura.bib` (pôvodná bibliografia; v tomto pracovnom adresári
  chýba),
- `../images/` (pôvodné obrázky; chýbajú),
- `figures/` a `tables/` (súčasť tohto adresára).

Ak niektorý z pôvodných súborov chýba, kompilácia zlyhá. Podrobnosti sú
v `TODO.md`.

## Merania

```bash
conda activate onepose312
python scripts/measure.py
python scripts/figures.py
```

Skripty sú iba na čítanie a nemenia repozitár. Výsledky sa ukladajú do
`tables/measurements.json` a `figures/`.

## Pravidlá

- Žiadne vymyslené čísla. Každé číslo je v `audit/discrepancies.md` a
  dá sa vystopovať k súboru, konfigurácii alebo meraniu.
- Neoverené tvrdenia sú v texte označené `\todo{...}` a v `TODO.md`.
- Pôvodný text sa neprepisuje bezdôvodne; zmeny sú v `patches/`.
- Repozitár sa needituje; všetky nové súbory sú v `thesis_draft/`.
