# Navrhované úpravy pôvodného textu (`main.txt`)

Tento adresár obsahuje návrhy zmien, ktoré sa **neaplikujú automaticky**.
Každá položka uvádza pôvodný text, nahradenie a dôvod. Číslovanie riadkov
odkazuje na `main.txt` v koreňovom adresári.

Súbor `main.txt` je pôvodná verzia; nové kapitoly sú v
`thesis_draft/chapters/`. Pri zlúčení odporúčam postupovať takto:

1. nahradiť kapitolu `Realizované experimenty` novou kapitolou
   `Experimenty a výsledky` (`05_experimenty_vysledky.tex`);
2. nahradiť kapitolu `Výsledky a zistenia` kapitolou `Diskusia`
   (`06_diskusia.tex`);
3. nahradiť kapitolu `Plán ďalšej práce` kapitolou `Záver a ďalšia
   práca` (`07_zaver.tex`);
4. doplniť nové kapitoly `Cieľ práce a metodika` a
   `Návrh a implementácia riešenia`;
5. v kapitole `Prehľad problematiky` doplniť nové podkapitoly z
   `02_sucasny_stav.tex` (OnePose++, DINOv2, hloc, ArUco);
6. vykonať jazykové opravy pôvodného textu (pozri `01_jazyk.md`).

---

## 1. Hardvér (pôvodný riadok 204)

**Pôvodne:**

> Spustenie riešení bolo vykonané na notebooku s 16 Gb operačnej pamäte,
> GPU GTX 1660 a CPU – Intel I-5 9300H.

**Nahradiť:**

> Experimenty sa vykonávali na notebooku s 16 GB operačnej pamäte a
> grafickou kartou NVIDIA GTX 1650 s 4 GB VRAM. Presný model procesora
> nebol zaznamenaný.

**Dôvod:** Autor potvrdil, že pôvodné údaje sú zastarané. Presný model
procesora nie je v repozitári ani v poznámkach; ak ho autor doplní, treba
ho uviesť.

---

## 2. Ciele práce (pôvodný riadok 77--86)

**Pôvodne:** tri všeobecné ciele (prehľad, výber metód, vyhodnotenie).

**Nahradiť:** päť konkrétnych cieľov z `chapters/03_ciel_metodika.tex`
(prostredie, ArUco zber, DINOv2 výber párov, masky, vyhodnotenie).

**Dôvod:** Pôvodné ciele neopisujú skutočnú prácu a nedajú sa jednoznačne
vyhodnotiť. Nové ciele priznávajú, že masková vetva je prototyp a XFeat
nebol implementovaný.

---

## 3. Masky a ich polarita (pôvodný riadok 245)

**Pôvodne:**

> ... manuálne aplikovať masky pomocou knižnice pycolmap a odstrániť
> body, ktoré nepatria ku objektu.

**Nahradiť:**

> ... aplikovať masky pomocou knižnice pycolmap a odstrániť body, ktoré
> sa ani raz nepremietli do masky objektu. Toto pravidlo je overené v
> kóde, ale na dátovej sade `coffee_mask` neodstráni žiadny bod, pretože
> všetky body sú aspoň raz v maske. Podrobnosti sú v kapitole 4, v časti
> o filtrovaní 3D bodov.

**Dôvod:** Pôvodná formulácia je v zásade správna, ale zamlčuje, že
pravidlo je veľmi mierne a jeho účinok nebol preukázaný. Presné znenie
pravidla je dôležité pre reprodukciu.

---

## 4. SAM3 „plnohodnotne nahrádza ARKit“ (pôvodný riadok 295)

**Pôvodne:**

> ... využitie modelu SAM3 na automatickú segmentáciu scény dokáže tento
> proprietárny hardvérový krok plnohodnotne nahradiť a poskytnúť čistejšie
> dáta pre SfM.

**Nahradiť:**

> ... SAM3 dokáže nahradiť 3D box pri filtrovaní bodov, ale nenahrádza
> celý krok zberu dát: polohy kamier a metrickú mierku stále dodáva
> ArUco zberač alebo známe pózy. Navyše masková vetva zatiaľ nevytvára
> anotácie pre inferenciu, takže ju nemožno považovať za plnohodnotnú
> náhradu.

**Dôvod:** Tvrdenie „plnohodnotne nahradiť“ nepodporujú dôkazy. Masky
nahrádzajú iba jednu časť (filtrovanie), nie zber ani mierku.

---

## 5. Výsledky maskovania (pôvodný riadok 290)

**Pôvodne:**

> ... vďaka maskovaniu výsledné mračná bodov sú vyššej kvality vďaka
> odstráneniu nerelevantných bodov. ... Aplikácia masky po rekonštrukcii
> dáva rovnaký výsledok ako pred ňou v zmysle presnosti ale zachováva len
> tie body, ktoré potrebujeme.

**Nahradiť:**

> Masky sú vizuálne presné, ale na dátovej sade `coffee_mask` aktuálne
> pravidlo neodstránilo žiadny bod. Prísnejšie pravidlá by odstránili
> 4,5 až 19,5 % bodov, ich vplyv na presnosť však nebol zmeraný. Tvrdenie
> o rovnakej presnosti pred a po maskovaní sa preto neuvádza.

**Dôvod:** Pôvodné tvrdenie je neoverené. Na získanom modeli filter
nemaže nič, takže „zachováva len tie body, ktoré potrebujeme“ neplatí.

---

## 6. Miska a 257 bodov (pôvodný riadok 257)

**Pôvodne:**

> Súhrnný počet bodov po aplikácii masiek je 257 bodov.

**Nahradiť:**

> Model zostal veľmi riedky; presný počet bodov sa v tejto práci
> nepodarilo overiť z uloženého artefaktu.

**Dôvod:** Číslo 257 nie je doložené v repozitári. Ak ho autor vie
doložiť (model alebo log), môže ho doplniť a označiť ako overené.

---

## 7. Zámena „Experiment 4“ (pôvodné riadky 264 a 292)

**Pôvodne:**

> \section{Experiment 4: Spustenie OnePose} ... Výsledky z tohto
> experimentu a z testovania COLMAPu (Experiment 4) ...

**Nahradiť:** Odkazy na nové číslo kapitoly/sekcie. V novom texte sú
experimenty v kapitole 5 a na COLMAP sa odkazuje ako na „predbežný
experiment s rekonštrukciou“, nie ako na „Experiment 4“.

**Dôvod:** V pôvodnom texte je „Experiment 4“ použitý pre OnePose aj pre
COLMAP, čo je nejednoznačné. Nová štruktúra číslovanie zjednocuje.

---

## 8. Plán ďalšej práce (pôvodné riadky 302--311)

**Pôvodne:** štyri body (XFeat, náhrada ARKit, tréning, evaluácia).

**Nahradiť:** sedem konkrétnych krokov z `chapters/07_zaver.tex`
(anotácie, mierka, pravidlá filtrovania, symetria párov, evaluácia
vlastných dát, XFeat/LightGlue, uzamknutie prostredia).

**Dôvod:** Pôvodný plán neodráža, čo je hotové a čo chýba. Nový zoznam
vychádza z auditu a je prioritizovaný.

---

## 9. Názvy kapitol

Pôvodné názvy `Realizované experimenty`, `Výsledky a zistenia` a `Plán
ďalšej práce` nahrádzajú tieto názvy:

- `Experimenty a výsledky`,
- `Diskusia: kedy metóda funguje a kedy nie`,
- `Záver a ďalšia práca`.

Pribudnú `Cieľ práce a metodika` a `Návrh a implementácia riešenia`.
Celý zoznam je v `CHAPTER_LIST.md`.

---

## 10. Bibliografia

- Kľúč `carion2025sam` z pôvodného textu nahradiť kľúčom
  `carion2025sam3` z `literatura_additions.bib`.
- Doplniť nové záznamy: `oquab2023dinov2`, `he2022oneposeplusplus`,
  `sarlin2019coarse`, `sarlin2020superglue`, `garrido2014aruco`,
  `zhang2000flexible`, `opencode2026`.
- Existujúci záznam `NotebookLM` ponechať a doplniť podľa prílohy B.

**Dôvod:** Nový text cituje zdroje, ktoré v pôvodnej bibliografii nie sú.
Všetky nové záznamy boli overené v Crossref alebo arXiv; softvérový
záznam `opencode2026` musí autor potvrdiť.
