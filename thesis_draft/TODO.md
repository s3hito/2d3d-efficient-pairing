# TODO a otvorené otázky

Zoznam obsahuje to, čo v správe chýba, čo treba overiť alebo čo musí
autor pred odovzdaním doplniť. Text je semestrálna správa, nie finálna
diplomová práca.

## 1. Pred kompiláciou

- Skontrolovať, či TeX Live obsahuje `tikz`, `booktabs`, `biblatex` a
  `csquotes`; balíky `algorithm` a `algpseudocode` už text nepotrebuje.
- Skontrolovať, či `\graphicspath{{../}{./}}` nájde `images/` v
  `thesis_draft/images/`.
- Po kompilácii skontrolovať nevyriešené odkazy a citácie, overfull
  boxy a číslovanie tabuliek/obrázkov.
- Pôvodná `literatura.bib` a `images/` už boli doplnené; overiť, že
  zostali na mieste.

## 2. Čísla a tvrdenia na overenie

- `\todo` v texte: pozri zoznam nižšie.
- Miska: pôvodný text uvádzal 257 bodov. Model sa nezachoval, preto sa
  číslo v novej verzii neuvádza ako výsledok.
- Predbežné experimenty s budovou: presný prompt, model a parametre sa
  nezachovali; text to priznáva.
- `my_object2`/`mug`: sada je v `data/demo/mug`; SfM použil 152 z 759
  anotovaných snímok (`down_ratio: 5`), model má 1 102 bodov a po
  filtrovaní 112. Testovacia sekvencia má 126 snímok a `pred_vis`, ale
  nemá GT. Pilotný CMD na anotovanej sekvencii je 0,028 / 0,112 /
  0,177; nie je to čistý benchmark.
- `test_coffee`: 425 z 426 snímok má `pred_vis`. Chýba vysvetlenie,
  prečo jedna snímka chýba.
- Presný model kamery pre kalibráciu (3840$\times$2160) nie je
  zaznamenaný.
- Presná verzia ovládača NVIDIA a distribúcie Ubuntu vo WSL2.
- Presný model procesora (pôvodný text uvádzal i5-9300H, autor potvrdil
  len GPU a RAM).
- Časovanie maskovej vetvy sa nezachytilo; text preto neuvádza žiadne
  čísla o rýchlosti.
- Špička pamäte GPU pri DINOv2 a SuperPoint nebola zmeraná.

### Zoznam `\todo` v texte

| Súbor | Riadok | Text |
|---|---|---|
| `chapters/B_ai_nastroje.tex` | 56 | verzia a dátum AI nástroja |
| `main_draft.tex` | 148 | text poďakovania |

## 3. Implementačné medzery

- Doplniť anotácie pre maskovú vetvu: buď volanie
  `feature_process.get_kpt_ann(...)`, alebo samostatný skript, ktorý
  vytvorí 2D--3D páry z filtrovaného modelu.
- Obnoviť metrickú mierku maskovej vetvy (ArUco doska, 3D box alebo
  známe pózy).
- Overiť pravidlá filtrovania („aspoň raz“, „väčšina“, „vždy“) nielen
  počtom bodov, ale aj presnosťou výslednej polohy.
- Ošetriť prázdne masky pri sprísnenom pravidle.
- Overiť formát masiek 0/1 pri nových dátach; kód testuje `== 1`.
- Porovnať DINOv2 s lacným pevným oknom 10--15 susedných snímok
  (počet párov, čas, kvalita rekonštrukcie).
- Zjednotiť jednotky zberača a OnePose: zberač vytvára milimetre,
  oficiálne dáta metre. Pred vyhodnotením `my_object2` treba polohy a
  box prepočítať (deliť 1000) alebo upraviť `scale` a CMD.
- Zosymetriť výber párov DINOv2 alebo aspoň zmerať, koľko párov sa
  stratí smerovým výberom.
- Doplniť `pycolmap` do `pyproject.toml` a zámku.
- Odstrániť zastaraný pin `onepose @ d871429` z
  `requirements_locked.txt`.
- Zjednotiť `opencv-python` a `opencv-python-headless`.
- Opraviť alebo odstrániť zastarané skripty v `scripts/`.
- Zvážiť integráciu XFeat alebo LightGlue a zmerať ju; bez merania
  netvrdiť, že je efektívnejšia. XFeat nahrádza SuperPoint, nie
  LightGlue. GATsSPG je natrénovaný na 256-d deskriptory SuperPointu;
  XFeat dáva 64-d deskriptory, takže bez pretrénovania GATsSPG a
  prebudovania SfM modelov ho nemožno len tak vymeniť.
- Rozhodnúť 2D--3D párovanie: (1) pretrénovať GATsSPG na XFeat,
  (2) priame párovanie XFeat deskriptorov s 3D bodmi + PnP,
  (3) retrieval databázových snímok + 2D--2D + PnP. Súčasná masková
  rekonštrukcia používa SIFT.

## 4. Text a štruktúra

- Skontrolovať, či nové kapitoly nadväzujú na pôvodné číslovanie a či
  zodpovedajú pokynom školiteľa („výskumná kapitola“ = kapitola 5).
- Zlúčiť `patches/00_PREHLAD.md` s pôvodným `main.txt`; návrhy nie sú
  aplikované automaticky.
- Doplniť abstrakt a kľúčové slová podľa oficiálnych pokynov (dĺžka,
  jazyk, formát).
- Doplniť oficiálne zadanie práce, čestné vyhlásenie a poďakovanie.
- Potvrdiť presnú podobu názvu práce a jeho veľkých písmen podľa
  oficiálneho zadania.
- Skontrolovať, či všetky obrázky majú slovenské popisy a sú na ne
  odkazy v texte.
- Prejsť text jazykovou korektúrou rodeného hovorcu; text je formálny,
  ale strojovo pripravený.
- Overiť, že sa v texte nevyskytuje „XFeat bol integrovaný“ alebo iné
  tvrdenie, ktoré odporuje auditu.

## 5. Bibliografia a AI

- Ponechať existujúci záznam `NotebookLM` a zlúčiť ho s prílohou B.
- Potvrdiť záznam `opencode2026` (presný názov, verzia, URL, dátum).
- Skontrolovať formát citácie AI nástrojov podľa smernice UK.
- Overiť, že všetky nové kľúče sa načítajú z `literatura_additions.bib`.

## 6. Oral defence prep — kľúčové práce

### OnePose (Sun et al., 2022)

- **Problém:** 6D poloha objektu bez CAD modelu a bez trénovania na
  konkrétnom objekte.
- **Myšlienka:** z krátkeho videa sa rekonštruuje riedky model, z neho sa
  vytvoria 2D--3D anotácie a pri inferencii sa párujú lokálne príznaky
  dotazu s 3D bodmi pomocou GNN.
- **Výsledok:** silná lokalizácia na nových objektoch bez CAD.
- **Obmedzenie:** potrebuje ARKit na polohy a box; náročný SfM; citlivý
  na málo texturované a odrazivé objekty.
- **Využitie v práci:** východiskový systém, ktorý práca modernizuje a
  nahrádza jeho závislosti.

### DINOv2 (Oquab et al., 2023)

- **Problém:** univerzálne vizuálne príznaky bez učiteľa, použiteľné bez
  doladenia.
- **Myšlienka:** veľký ViT trénovaný samostatne na kurátorovanej množine;
  CLS token slúži ako globálny deskriptor snímky.
- **Výsledok:** kvalitné príznaky pre klasifikáciu, segmentáciu a
  vyhľadávanie.
- **Obmedzenie:** globálny deskriptor nahrádza geometriu vzhľadom;
  centrovaný výrez stráca okraje.
- **Využitie v práci:** experimentálny výber párov pre SfM namiesto
  ko-viditeľnosti.

### SAM3 (Carion et al., 2025)

- **Problém:** segmentácia ľubovoľných konceptov zadaných textom alebo
  vizuálnym promptom.
- **Myšlienka:** jeden model spája detekciu, segmentáciu a sledovanie;
  hlava prítomnosti znižuje halucinácie.
- **Výsledok:** silná segmentácia nových konceptov bez tréningu na
  konkrétnu triedu.
- **Obmedzenie:** kvalita závisí od promptu; prázdne masky; nie je
  zaručená konzistencia medzi snímkami.
- **Využitie v práci:** masky objektu na filtrovanie 3D bodov.

## 7. Reprodukcia meraní

Merania v `tables/measurements.json` vznikli skriptom:

```bash
conda activate onepose312
python thesis_draft/scripts/measure.py
python thesis_draft/scripts/figures.py
```

Skripty sú iba na čítanie a nemenia repozitár. Pri zmene dát (napr.
pribudne `my_object2`) ich treba spustiť znova a aktualizovať text.

## 8. Známe obmedzenia tohto návrhu

- Text je správa o rozpracovanom riešení, nie finálna verzia; chýba
  jazyková korektúra rodeného hovorcu.
- Kapitola 2 preberá pôvodný text; nie všetky tvrdenia z pôvodnej verzie
  boli overené (napr. presné čísla o budove a miske).
- Nie je možné overiť kompiláciu v tomto prostredí ani výsledný počet
  strán; predchádzajúca kompilácia mala 68 strán, nová verzia je
  výrazne kratšia.
