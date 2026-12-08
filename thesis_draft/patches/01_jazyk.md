# Jazykové a terminologické opravy pôvodného textu

Nový text v `chapters/02_sucasny_stav.tex` preberá pôvodné kapitoly
`Prehľad problematiky` a `Použité nástroje a metódy` s týmito opravami.
Nejde o vecné zmeny; ide o preklepy, nesprávne tvary a terminológiu.
Tabuľka uvádza len výber najvýraznejších prípadov.

| Pôvodne | Opravené | Poznámka |
|---|---|---|
| salientné | význačné | slovenský termín |
| numerické vektory | číselné vektory | |
| Porovnavanie | Porovnanie | |
| exastive matching | exhaustive matching | preklep |
| vocabulaty tree | vocabulary tree | preklep |
| COLMAPov pipeline | reťazec spracovania COLMAP | terminológia |
| „state-of-the-art“ system | najmodernejší systém | |
| opev-vocab | open-vocabulary | preklep |
| vlasnosťou | vlastnosťou | |
| miliony | milióny | |
| odrážajúci povrch | odrazivý povrch | |
| reflexnym | reflexným | |
| výsledne mračná bodov | výsledné mračná bodov | zhoda |
| Síce to nie je najlepší výsledok | Hoci to nie je najlepší výsledok | |
| objekt nemal dobru textúru | objekt nemal dobrú textúru | |
| 16 Gb | 16 GB | jednotky |
| torch verzie 2.10.0 | torch 2.13.0 (overené v prostredí) | aktualizácia |

Ďalšie odporúčania:

- Zjednotiť používanie výrazov „snímka“ (frame) a „obrázok“ (image).
  V novom texte sa pre video snímky používa „snímka“, pre obrázky
  všeobecne „obrázok“.
- Písať „2D--3D“ s dvoma spojovníkmi (en dash), nie „2D-3D“.
- Namiesto „datasete“ používať „datová sada“.
- Namiesto „pipeline“ pri prvom použití uviesť „reťazec spracovania
  (pipeline)“ a ďalej používať slovenský termín.
- Názvy súborov a adresárov písať v `\texttt{}` a podčiarknik escapovať
  ako `\_`.
