# Zoznam kapitol / Chapter list

Návrh štruktúry semestrálnej správy. Slovenské názvy sú záväzné pre
text; anglické sú pracovné pre abstrakt a komunikáciu so školiteľom.
Text je správa o rozpracovanom riešení, nie finálna verzia diplomovej
práce.

| # | Slovenský názov | English title | Súbor | Stav |
|---|---|---|---|---|
| 1 | Úvod | Introduction | `chapters/01_uvod.tex` | nové |
| 2 | Súčasný stav problematiky | State of the Art | `chapters/02_sucasny_stav.tex` | pôvodné + doplnené |
| 3 | Rozsah práce a metodika | Scope and Methodology | `chapters/03_ciel_metodika.tex` | nové |
| 4 | Návrh a implementácia riešenia | Design and Implementation | `chapters/04_navrh_implementacia.tex` | nové, jadrová kapitola |
| 5 | Experimenty a výsledky | Experiments and Results | `chapters/05_experimenty_vysledky.tex` | nové, výskumná kapitola |
| 6 | Diskusia: kedy metóda funguje a kedy nie | Discussion: When the Method Works and When It Does Not | `chapters/06_diskusia.tex` | nové |
| 7 | Záver a ďalšia práca | Conclusion and Future Work | `chapters/07_zaver.tex` | nové |
| A | Stručný návod na spustenie | Quick Start Guide | `chapters/A_navod.tex` | nové |
| B | Použitie nástrojov umelej inteligencie | Use of AI Tools | `chapters/B_ai_nastroje.tex` | nové |

## Poznámky k členeniu

- Kapitola 2 preberá pôvodné kapitoly `Prehľad problematiky` a
  `Použité nástroje a metódy`. Nové sú podkapitoly o OnePose++,
  DINOv2, hloc a ArUco.
- Kapitola 3 nevymedzuje formálne ciele, ale rozsah semestrálnej práce:
  čo sa skúšalo, na akých dátach a s akými metrikami. Zdôrazňuje, že
  ide o experimenty, nie o hotový systém.
- Kapitola 4 je jadrová implementačná kapitola. Opisuje pôvodný
  reťazec, modernizáciu prostredia, ArUco zberač, masky SAM3, DINOv2,
  pycolmap a filtrovanie. Zámerne neuvádza všetky implementačné
  detaily; tie sú v audite a v kóde.
- Kapitola 5 nesie označenie „výskumná“ podľa dohody so školiteľom.
  Obsahuje predbežné experimenty, referenčný beh, vlastné dáta a
  merania efektívnosti.
- Kapitola 6 je nová; nahrádza pôvodnú kapitolu `Výsledky a zistenia`
  a rozširuje ju o analýzu zlyhaní.
- Kapitola 7 nahrádza pôvodnú kapitolu `Plán ďalšej práce`.
- Príloha A má mať približne jednu stranu.
- Príloha B je návrh; autor ju musí doplniť podľa smernice UK.

## Pôvodné kapitoly a ich osud

| Pôvodná kapitola | Nové umiestnenie |
|---|---|
| Úvod | Kapitola 1 (prepísaná) |
| Prehľad problematiky | Kapitola 2 |
| Použité nástroje a metódy | Kapitola 2 |
| Realizované experimenty | Kapitola 5 |
| Výsledky a zistenia | Kapitola 6 |
| Plán ďalšej práce | Kapitola 7 |
