# TODO a otvorené otázky

Zoznam obsahuje všetko, čo v návrhu chýba, čo treba overiť alebo čo musí
autor pred odovzdaním doplniť. Položky označené **[blokujúce]** bránia
finálnej kompilácii alebo obhajobe.

## 1. Pred kompiláciou

- **[blokujúce]** V tomto pracovnom adresári chýba pôvodný
  `literatura.bib`. `main_draft.tex` ho načíta z `../literatura.bib`, ak
  existuje; inak sa objavia nevyriešené citácie. Skopírujte ho do
  koreňového adresára. Z pôvodnej bibliografie sa očakávajú kľúče
  `sun2022onepose`, `li2008comprehensive`, `detone2018superpoint`,
  `lindenberger2023lightglue`, `potje2024xfeat`,
  `schonberger2016colmap` a `NotebookLM`; overte, že tam sú.
- **[blokujúce]** Chýba adresár `images/` s pôvodnými obrázkami
  (`Superpoin_comparison.png`, `Lightglue_performace.png`,
  `colmap_building_mask_1.png`, `bowl.jpg` atď.). Nový text ich
  odkazuje; bez nich kompilácia zlyhá.
- **[blokujúce]** V prostredí nie je `pdflatex`, `biber` ani `latexmk`.
  Kompiláciu treba vykonať na stroji s TeX Live:
  `pdflatex main_draft && biber main_draft && pdflatex main_draft &&
  pdflatex main_draft` z adresára `thesis_draft/`.
- Skontrolovať, či TeX Live obsahuje balíky `algorithm`,
  `algpseudocode`, `tikz`, `booktabs`, `biblatex` a `csquotes`.
- Skontrolovať, či `\graphicspath{{../}{./}}` nájde `images/` aj
  `figures/` pri kompilácii z `thesis_draft/`.
- Po kompilácii skontrolovať nevyriešené odkazy a citácie, overfull boxy
  a číslovanie tabuliek/obrázkov.

## 2. Čísla a tvrdenia na overenie

- **[blokujúce]** `\todo` v texte: pozri zoznam nižšie. Každý `\todo`
  musí pred odovzdaním zmiznúť alebo byť nahradený overeným údajom.
- Miska: pôvodný text uvádzal 257 bodov. Číslo sa nedá overiť z
  uloženého modelu; chýba model alebo log. Ak ho autor nájde, doplní ho
  a označí ako overený.
- Predbežné experimenty s budovou: chýba presný prompt, model,
  rozlíšenie a parametre. Obrázky sú prevzaté z prvej verzie práce.
- `my_object2`: autor uvádza nestabilné výsledky po auguste, ale v
  repozitári nie je výsledok ani log. Doplniť odkaz alebo explicitne
  uviesť, že ide o ústne pozorovanie.
- `test_coffee`: 425 z 426 snímok má `pred_vis`. Chýba vysvetlenie, prečo
  jedna snímka chýba. Možno ide o prvú alebo poslednú snímku; overiť.
- Presný model kamery pre kalibráciu (3840$\times$2160) nie je
  zaznamenaný.
- Presná verzia ovládača NVIDIA a distribúcie Ubuntu vo WSL2.
- Presný model procesora (pôvodný text uvádzal i5-9300H, autor potvrdil
  len GPU a RAM).
- Časovanie maskovej vetvy: pycolmap nevypisuje časové značky. Ak treba
  tvrdenie o rýchlosti, doplniť meranie `time` alebo profilovanie.
- Špička pamäte GPU pri DINOv2 a SuperPoint nebola zmeraná.

### Zoznam `\todo` v texte

| Súbor | Riadok | Text |
|---|---|---|
| `chapters/05_experimenty_vysledky.tex` | 49 | prompt/model pre experiment s budovou |
| `chapters/05_experimenty_vysledky.tex` | 91 | počet bodov misky |
| `chapters/05_experimenty_vysledky.tex` | 290 | výsledok pre `my_object2` |
| `chapters/B_ai_nastroje.tex` | 56 | verzia a dátum AI nástroja |
| `main_draft.tex` | 147 | text poďakovania |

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
- Overiť hypotézu o nekonzistentných indexoch `reproj_box/` v zberači.
- **[blokujúce pre CMD]** Zjednotiť jednotky zberača a OnePose: zberač
  vytvára milimetre, oficiálne dáta metre. Pred vyhodnotením `my_object2`
  treba polohy a box prepočítať (delíť 1000) alebo upraviť `scale` a CMD.
- Zosymetriť výber párov DINOv2 alebo aspoň zmerať, koľko párov sa
  stratí smerovým výberom.
- Overiť, či `pycolmap.extract_features` pred `import_images` funguje
  rovnako vo všetkých verziách pycolmap.
- Doplniť `pycolmap` do `pyproject.toml` a zámku.
- Odstrániť zastaraný pin `onepose @ d871429` z
  `requirements_locked.txt`.
- Zjednotiť `opencv-python` a `opencv-python-headless`.
- Opraviť alebo odstrániť zastarané skripty v `scripts/`.
- Zvážiť integráciu XFeat alebo LightGlue a zmerať ju; bez merania
  netvrdiť, že je efektívnejšia.

## 4. Text a štruktúra

- Skontrolovať, či nové kapitoly nadväzujú na pôvodné číslovanie a či
  zodpovedajú pokynom školiteľa („výskumná kapitola“ = kapitola 5).
- Zlúčiť `patches/00_PREHLAD.md` s pôvodným `main.txt`; návrhy nie sú
  aplikované automaticky.
- Doplniť abstrakt a kľúčové slová podľa oficiálnych pokynov (dĺžka,
  jazyk, formát).
- Doplniť oficiálne zadanie práce, čestné vyhlásenie a poďakovanie.
- Potvrdiť presnú podobu názvu práce a jeho veľkých písmen podľa
  oficiálneho zadania; v `main_draft.tex` je zatiaľ prevzatý z `main.txt`.
- Skontrolovať, či všetky obrázky majú slovenské popisy a sú na ne
  odkazy v texte.
- Prejsť text jazykovou korektúrou rodeného hovorcu; nový text je
  formálny, ale strojovo pripravený.
- Overiť, že sa v texte nevyskytuje „XFeat bol integrovaný“ alebo iné
  tvrdenie, ktoré odporuje auditu.

## 5. Bibliografia a AI

- Ponechať existujúci záznam `NotebookLM` a zlúčiť ho s prílohou B.
- Potvrdiť záznam `opencode2026` (presný názov, verzia, URL, dátum).
- Skontrolovať formát citácie AI nástrojov podľa smernice UK.
- Overiť, že všetky nové kľúče sa načítajú z `literatura_additions.bib`.
- Ak škola vyžaduje konkrétny štýl, prispôsobiť `biblatex` (teraz
  `numeric`, `sorting=none`, `backend=biber`).

## 6. Oral defence prep — kľúčové práce

### OnePose (Sun et al., 2022)

- **Problém:** 6D poloha objektu bez CAD modelu a bez trénovania na
  konkrétnom objekte.
- **Myšlienka:** z krátkeho videa sa rekonštruuje riedky model, z neho sa
  vytvoria 2D--3D anotácie a pri inferencii sa párujú lokálne príznaky
  dotazu s 3D bodmi pomocou GNN.
- **Výsledok:** silná lokalizácia na nových objektoch bez CAD; autori
  ukazujú odolnosť voči zmene pohľadu a osvetlenia.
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
  vyhľadávanie; dobrý pomer kvality a jednoduchosti.
- **Obmedzenie:** globálny deskriptor nahrádza geometriu vzhľadom;
  centrovaný výrez stráca okraje; nie je to párovač lokálnych príznakov.
- **Využitie v práci:** výber párov pre SfM namiesto ko-viditeľnosti.

### SAM3 (Carion et al., 2025)

- **Problém:** segmentácia ľubovoľných konceptov zadaných textom alebo
  vizuálnym promptom, vrátane videa.
- **Myšlienka:** jeden model spája detekciu, segmentáciu a sledovanie;
  hlava prítomnosti znižuje halucinácie.
- **Výsledok:** silná segmentácia nových konceptov bez tréningu na
  konkrétnu triedu.
- **Obmedzenie:** kvalita závisí od promptu; prázdne masky; nie je
  zaručená konzistencia medzi snímkami.
- **Využitie v práci:** masky objektu na filtrovanie 3D bodov.

### SuperPoint + SuperGlue (Detone et al., 2018; Sarlin et al., 2020)

- **Problém:** robustné lokálne príznaky a párovanie dvoch snímok.
- **Myšlienka:** SuperPoint je samonadizujúci sa detektor a deskriptor;
  SuperGlue je GNN párovač s pozornosťou.
- **Výsledok:** silný základ pre SfM a lokalizáciu, široko používaný.
- **Obmedzenie:** nároky na GPU a pamäť; pri málo texturovaných scénach
  zlyháva.
- **Využitie v práci:** predvolený reťazec OnePose, referenčný bod pri
  úvahách o XFeat/LightGlue.

## 7. Reprodukcia meraní

Merania v `tables/measurements.json` vznikli skriptom:

```bash
conda activate onepose312
python thesis_draft/scripts/measure.py
python thesis_draft/scripts/figures.py
```

Skripty sú iba na čítanie a nemenia repozitár. Ak sa zmení stav dát
(napr. pribudne `my_object2`), treba ich spustiť znova a aktualizovať
`tables/measurements.json` aj text.

## 8. Známe obmedzenia tohto návrhu

- Text je návrh, nie finálna verzia; chýba jazyková korektúra rodeného
  hovorcu.
- Kapitola 2 preberá pôvodný text; nie všetky tvrdenia z pôvodnej verzie
  boli overené (napr. presné čísla o budove a miske).
- Obrázky z pôvodnej verzie nie sú v tomto pracovnom adresári, takže
  vizuálna kontrola starých experimentov nebola možná.
- Nie je možné overiť kompiláciu ani výsledný počet strán.
