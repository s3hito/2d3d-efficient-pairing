# Semestrálna správa — summer 2026

Návrh semestrálnej správy o rozpracovanom riešení. Text vychádza z
repozitára `2d3d-efficient-pairing` a z auditu v `audit/`. Nie je to
finálna diplomová práca; zodpovedá približne polovici plánovaného
rozsahu.

## O projekte

Projekt vychádza z OnePose, systému na odhad 6D polohy objektu bez CAD
modelu. Pôvodný OnePose je previazaný s iOS aplikáciou, ARKitom a
známymi polohami kamier. Semestrálna práca skúšala, ktoré z týchto
závislostí sa dajú nahradiť v súčasnom prostredí a čo sa pri tom
pokazí. Nejde o hotový systém; ide o overenie komponentov a o
pomenovanie medzier.

## Čo vzniklo

- Port OnePose do Pythonu 3.12 a súčasného PyTorch; referenčný beh na
  oficiálnej vzorke dosiahol CMD 0,84 / 0,95 / 0,96 na 562 snímkach.
- Experimentálny ArUco zberač s rozšírením o vstup z videa,
  prechádzanie snímok a export vstupu v tvare, ktorý očakáva OnePose.
  Vytvoril sadu `my_object2` s kanvičkou (759 vzoriek z 881 snímok).
- Experimentálny výber párov pomocou DINOv2 pre maskovú vetvu bez
  známych pôz: 4 331 párov namiesto 367 653 pri úplnom párovaní.
- Masková vetva so SAM3 a pycolmap: 858 registrovaných snímok,
  171 065 bodov pred filtrovaním a 99 550 po ňom (41,8 % odstránených).
- Meracie a vizualizačné skripty, audit repozitára, tabuľky, obrázky a
  tento text.

## Čo sa nepodarilo alebo sa opustilo

- Pôvodná cesta cez iOS aplikáciu a ARKit sa nedala použiť, pretože
  servery aplikácie boli nedostupné. ArUco zberač ju nahradil iba
  experimentálne a do maskovej vetvy sa neintegroval.
- DINOv2 sa nepotvrdil ako efektívnejšia náhrada výberu párov. Vybrané
  páry sú prevažne susedné snímky; porovnanie s lacným pevným oknom
  5–10 snímok sa nestihlo.
- Masková vetva nie je end-to-end: nevytvára anotácie, nemá metrickú
  mierku a nedá sa z nej spustiť inferencia.
- Integrácia XFeat alebo LightGlue sa neimplementovala.
- Podrobný opis implementačných detailov, súradnicových transformácií a
  starých pomocných skriptov sa z textu odstránil; zostal iba v kóde a
  v audite.
- Predbežné experimenty s budovou a miskou sú iba kvalitatívne; presné
  nastavenia sa nezachovali.

## Kde hľadať detaily

- `CHAPTER_LIST.md` — štruktúra kapitol.
- `TODO.md` — otvorené úlohy a zvyšné `\todo`.
- `audit/discrepancies.md` — overené a vyvrátené tvrdenia.
- `patches/` — navrhované zmeny pôvodného `main.txt`.

## Štruktúra

```
thesis_draft/
  audit/                  # audit repozitára, dôkazy, discrepancies.md
  chapters/               # kapitoly a prílohy (.tex)
  figures/                # vygenerované obrázky
  tables/                 # tabuľky + measurements.json
  patches/                # návrhy zmien pôvodného main.txt (neaplikované)
  scripts/                # measure.py, figures.py (iba na čítanie)
  images/                 # pôvodné obrázky práce
  literatura.bib          # pôvodná bibliografia
  literatura_additions.bib
  main_draft.tex          # hlavný súbor
  TODO.md                 # otvorené úlohy a neoverené tvrdenia
  CHAPTER_LIST.md         # zoznam kapitol SK/EN
```

## Kompilácia

Vyžaduje TeX Live s `pdflatex`, `biber`, `biblatex`, `tikz` a
`booktabs`. Z adresára `thesis_draft/`:

```bash
pdflatex -interaction=nonstopmode main_draft
biber main_draft
pdflatex -interaction=nonstopmode main_draft
pdflatex -interaction=nonstopmode main_draft
```

`main_draft.tex` používa `graphicspath` tak, aby našiel `images/` aj
`figures/`. Ak sa pôvodná `literatura.bib` nahradí inou verziou,
skontrolujte, či obsahuje všetky kľúče z `main.txt`.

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
