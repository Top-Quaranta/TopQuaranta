# El pla: què està obert ara

> Decidit amb Miquel el 27-12-2026. Este document **mana** sobre la llista
> de passets de `estrategia.md`, que queda com a catàleg d'idees. Si una
> cosa no és ací, no es fa ara. Es revisa el primer dissabte de cada mes.

## La regla

Tres fronts oberts fins a l'abril de 2027. Tot el demés, a la nevera.

1. **La base: la cua de cançons al dia.** Una cançó sense decidir no pot
   entrar al top ni compta a l'índex. Estudi del 27-12: la «baixada» de
   visualitzacions de la tardor era això (de les cançons eixides a
   l'agost, 55 aprovades de 603) més els èxits que fan un any i ixen de
   la mesura. Cap número és fiable sense una activitat estable durant
   mesos.
2. **La mesura: l'índex muntat i callat.** Que acumule un 2027 net per
   mirar-lo mes a mes. No es publica ni se'n trauen tendències fins que
   la cua haja estat al dia uns quants mesos.
3. **La gent: més gestors i segells.** És el que fa créixer el projecte.

**A la nevera fins a l'abril:** concerts, festivals i concursos (línia D),
col·laboracions i nexe (tanda 6), giny i nota per a mitjans (tanda 7),
ràdio, La Veu, institucions, puntuació única (0f–0g). No es comencen ni
es proposen.

## El ritme

| Quan | Miquel | La rutina diària (sola) | Sessió amb Claude |
|---|---|---|---|
| Cada dia | 10 minuts: la llista de Spotify «per decidir» | Vídeos dubtosos, salut dels crons, un PR menut del focus del mes, part de tres línies | — |
| Un dia a la setmana | — | — | Fusionar els PR de la rutina, un lot d'Instagram, revisar respostes de gestors i segells |
| Dissabte | Mirar el top | — | — |
| Primer dissabte de mes | Mirar l'índex del mes | — | Una peça cap a fora; revisar este document |

L'únic deure diari de Miquel és la llista. La rutina no pot llegir
Instagram ni el correu ni veure la base de dades: tot això és de la
sessió setmanal.

## Focus de cada mes

Els passos marcats **[rutina]** caben en un PR revisable i no necessiten
dades de producció: són els que la rutina diària pot agafar, en ordre, un
per dia com a molt. Els marcats **[sessió]** necessiten producció o una
decisió. Quan un pas es fusiona, es ratlla ací en el mateix PR.

### Gener — l'índex muntat i l'informe de l'any

1. ~~**[rutina]** `ranking/index.py`: una setmana la base de la qual cau
   abans del 19-08-2026 (quan comença el detall per vídeo) dona
   `visualitzacions = None`, no una xifra parcial.~~
2. ~~**[rutina]** Porta d'API de staff amb l'índex agregat per mes
   (visualitzacions, cançons mesurades, cançons noves, debuts).~~
3. ~~**[rutina]** Pàgina `/staff/index` que la llig: una taula per mes i
   una nota fixa que diu què mesura i què no. Només staff.~~
4. **[sessió]** Continuar mesurant les cançons després de l'any, només
   per a l'índex i sense tocar el top. Abans cal mirar la quota de
   YouTube.
5. **[sessió]** Informe «La música en català el 2026» (passets 7 i 8 de
   l'estratègia): artistes, cançons, comarques, segells. Sense tendències
   de visualitzacions.

### Febrer — a les portes

Passets 9, 10 i 11 de l'estratègia: què distingeix les cançons que entren
de les que queden entre el 41 i el 100 (**[sessió]**, amb les dades de
`TopPortes` des del 02-01), i al tauler del gestor «has quedat el N, t'han
faltat X visualitzacions» i «què li falta al teu perfil» (**[rutina]**
una vegada feta l'anàlisi).

### Març — segells

Passets 13, 14 i 17: seguiment del pilot (**[sessió]**), compte de segell
amb un usuari i molts artistes (**[rutina]**, en uns quants PR), segona
tanda de correus (**[sessió]**).

### Abril — aniversari del top (13 d'abril)

Primera comparació seriosa. Es decideix si l'índex es fa públic i quin
front de la nevera s'obri.

## Com sabrem si va bé (a l'abril)

- La cua de cançons d'artistes aprovats, per davall de 200 durant un mes
  seguit (el 27-12: 2.160).
- L'índex calculat cada setmana sense forats i mesurant també les cançons
  de més d'un any.
- 30 gestors (el 27-12: 13) i un segell amb compte.
