# Estratègia i roadmap 2027

> Proposta del 26-12-2026, escrita amb Miquel. No és un contracte: és
> l'ordre en què creiem que val la pena fer les coses i per què. El dia a
> dia viu a `docs/history/roadmap.md`; els límits, a `MANIFEST.md`.

## 1. On som

- **La mesura:** top 40 setmanal a 10 territoris des del 13-04-2026, amb
  visualitzacions de YouTube (4.265 cançons amb vídeo, senyal diari).
- **El catàleg:** 2.471 artistes aprovats, tots amb localitat i comarca;
  32 % amb gènere; 28 % amb Instagram; 1.310 cançons amb col·laboradors
  (3.238 parelles cançó–artista); segell de 6.000 àlbums.
- **La gent:** 221 artistes han estat a algun top el 2026; 13 gestors
  (el primer amb enllaç personal, el 26-12); cap segell; cap mitjà que ens
  citi amb regularitat.
- **El que no tenim:** res sobre directes (concerts, festivals, concursos)
  i cap sèrie que digui si l'escena creix.

## 2. La tesi

L'objectiu és el del manifest: demostrar cada setmana, amb dades, que la
música en català està viva i creix. Però un número sol no canvia res. Per
ser creïble necessita que l'escena el mantingui (cançons confirmades,
catàleg complet), i per ser vist necessita que l'escena el mogui.

D'aquí surt la segona pota: **ser útil a qui fa la música**. No com a
favor, sinó com a motor:

```
dades que ja tenim → eines útils per a artistes i segells
        ↑                                   ↓
número més creïble i més vist  ←  més gestors, catàleg millor
```

Cada eina s'ha de poder defensar amb una de dues frases: «millora les
dades» o «fa arribar el número a més gent». Si no, no es fa.

**Límits que no es toquen (manifest):** ningú paga per una posició ni per
aparèixer més; les dades són CC BY i no es venen; no es rastreja ningú.
Una eina per a segells és un servei a l'escena, no un producte de pagament.

## 3. Cinc línies de treball

### A. La mesura: protegir-la i ensenyar que creix

1. Un vídeo de YouTube compta per a una sola cançó (avui 143 vídeos estan
   assignats a més d'una; 3 ja han doblat entrada al top).
2. Cançons que no ens arriben perquè no són a Deezer: comparar el catàleg
   de Spotify de cada artista amb el nostre i avisar (cas Duplicats).
3. **L'índex:** una pàgina pública amb tres sèries setmanals —
   visualitzacions totals del catàleg, cançons noves, artistes nous — i la
   seva evolució. És l'única manera de sostenir la paraula «creix».
4. **L'informe de l'any** («La música en català el 2026»), al gener: qui,
   on, quant, quins segells, quines comarques. Peça per a mitjans.

### B. Eines per a l'artista: «què puc fer jo»

El que ja hi ha: pàgina de l'any, avisos d'entrada al top, edició del
perfil. El que proposem, per ordre de valor:

1. **A les portes.** Avui només desem els 40 primers. Si desem fins al
   lloc 100, podem dir a un grup: «aquesta setmana has quedat el 47; t'han
   faltat 1.800 visualitzacions; les cançons que van entrar les van fer en
   tants dies». És la dada més demanada i la tenim calculada i llençada.
2. **L'espenteta, amb llista concreta.** Per a qui es queda fora: què li
   falta *al perfil* (vídeo oficial sense assignar, canal sense reclamar,
   cançó pendent de confirmar, Instagram sense enllaçar) i què fan els
   que entren (dia de publicació, vídeo propi o «topic», temps fins al
   primer top). Primer cal fer l'anàlisi amb les nostres dades i veure què
   distingeix de veritat els que entren; no es recomana res que no es
   pugui ensenyar amb xifres.
3. **Col·laboracions.** Tenim el graf (3.238 parelles), la comarca de
   tothom, el segell i una part del gènere. Dues coses possibles:
   - *Mesurar:* una col·laboració porta més visualitzacions? A qui
     beneficia? Si la resposta és sí, és un titular i un argument.
   - *Proposar:* «grups propers»: mateixa comarca o veïna, mida semblant,
     amics dels teus col·laboradors, sense haver gravat junts. Sempre com a
     suggeriment explicat («per què us ho proposem»), mai com a rànquing.
4. **Fer de nexe.** Directori per comarca i estil, i missatges entre
   gestors verificats (la missatgeria de comunitat ja existeix). Serveix
   per compartir cartell, teloners, bolos d'anada i tornada.
5. **Gènere, quan toqui.** Està aparcat perquè no el sabem definir. Els
   gestors que ja el posin i els segells el faran madurar sols.

### C. Segells i agències

1. Pàgina de l'any per segell (feta) i pilot per correu amb tres:
   Propaganda pel Fet! (13 artistes al top), Produccions Blau (11) i
   Delirics (9).
2. Un compte per a tot el catàleg, aprovat artista per artista.
3. **Alertes de distribució:** «aquestes cançons vostres són a Spotify i no
   a Deezer». Per a un segell és un problema que no sap que té.
4. Resum setmanal del catàleg: qui entra, qui puja, qui es queda a les
   portes.
5. Agències de management i booking: no en tenim cap dada; es recullen a
   mà de les bios d'Instagram a mesura que fem els lots.

### D. El directe: concerts, festivals i concursos

És el buit més gran i, per a una escena amb poc suport institucional, el
que més pesa: un grup que comença viu dels bolos. Recerca del 26-12:

| Què | Què hi ha | Com s'hi entra |
|---|---|---|
| Altaveu (agenda dels Països Catalans) | La font més completa; cada concert en dades estructurades i RSS | CC BY-NC-ND: demanar acord abans |
| Viasona (només música en català) | Agenda enllaçada a la seva base de grups; formulari obert | Només HTML, darrere de Cloudflare: acord, no extracció |
| Agenda cultural de la Generalitat | API oberta, actualitzada cada dia | Reutilitzable amb atribució; només Catalunya; sense camp d'artista |
| IVC (Generalitat Valenciana) | Dades obertes, CC BY | Només sales de l'IVC |
| Bandsintown, Songkick | — | Tancats a tercers o de pagament: descartats |
| Festivals | Cap llista reutilitzable; 91 fitxes a Wikidata (CC0) | Taula pròpia d'uns 100, feta a mà |
| Concursos i convocatòries | Cap agregador; notícies soltes a Enderrock | Calendari propi d'unes 30 convocatòries |
| «Envia'l una vegada a totes les agendes» | No existeix | Cap agenda té API d'escriptura: només amb acords |

Ordre proposat:

1. **Agenda pròpia mínima.** El gestor afegeix un concert (data, municipi,
   sala, enllaç d'entrades). Surt a la fitxa, al mapa i en una agenda
   setmanal, i s'exporta en dades obertes. Comença buida, però és nostra i
   dona un motiu més per ser gestor.
2. **Parlar amb Altaveu i Viasona.** Proposta d'intercanvi: nosaltres els
   passem els concerts que entrin els gestors; ells ens deixen llegir la
   seva agenda. Si surt, «envia'l una vegada» existeix sense construir-lo.
3. **Importar el que és obert** (Generalitat, IVC) casant títols amb el
   nostre catàleg.
4. **Mapa de festivals** amb cartells: taula feta a mà a partir de
   Wikidata i dels mitjans. Dona una mesura nova i molt nostra: **quanta
   música en català programa cada festival**.
5. **Calendari de concursos i ajuts**, amb avís als gestors de grups
   emergents quan s'obre una convocatòria. És un buit real: no ho fa ningú.

### E. Fer viatjar el número

1. Informe de l'any i índex (línia A) pensats per ser citats.
2. Un mitjà que publiqui el top cada setmana: giny incrustable i nota de
   premsa automàtica el dissabte.
3. Artistes i segells que comparteixen: targetes de l'any (fetes), targeta
   setmanal per artista, pàgina de segell.

## 4. Roadmap

Fites, no dates de calendari; l'ordre importa més que el trimestre.

**Gener–març**
- Vídeo compartit arreglat (A1) i guardar el top fins al lloc 100 (B1).
- Informe de l'any i pàgina de l'índex (A3, A4).
- Pilot de segells i alertes de distribució (C1–C3).
- Agenda pròpia mínima (D1) i primera conversa amb Altaveu i Viasona (D2).
- Anàlisi: què distingeix les cançons que entren, i què fa una
  col·laboració (B2, B3 *mesurar*).

**Abril–juny** (primer aniversari dels tops, 13 d'abril: primera
comparació any contra any)
- «A les portes» i «l'espenteta» al tauler del gestor (B1, B2).
- Mapa de festivals amb quota de música en català (D4), a temps per a
  l'estiu.
- Importació d'agendes obertes (D3).

**Juliol–setembre**
- «Grups propers» i directori per comarca (B3 *proposar*, B4).
- Calendari de concursos i ajuts amb avisos (D5).
- Giny per a mitjans i nota setmanal (E2).

**Octubre–desembre**
- Resum setmanal per a segells (C4).
- Segon informe de l'any, ara amb directes i festivals.

**Com sabrem si va bé** (a final de 2027; xifres orientatives): 100
gestors, 8 segells, 500 concerts a l'agenda, un mitjà que ens cita cada
setmana, i l'índex publicat 52 setmanes seguides.

## 4 bis. Passets

Cada passet cap en una sessió i deixa alguna cosa que es pot veure. Estan
en l'ordre en què els faríem; els marcats amb ✋ necessiten Miquel (una
decisió o parlar amb algú), la resta es poden fer sols.

**Tanda 1 — la mesura no pot fallar**

1. Llistar els 143 vídeos compartits i classificar-los: mateixa cançó
   reeditada, versió amb convidat, o error d'assignació.
2. Regla al càlcul: un vídeo compta per a una sola cançó (la més antiga
   amb aquell vídeo). *Fet quan:* cap top nou té dues entrades amb el
   mateix vídeo, amb test.
3. Netejar els tops passats afectats (3 vídeos) com es va fer amb
   Siderland. ✋ confirmar que es poden tocar tops publicats.
4. Desar el càlcul fins al lloc 100 (no només 40). *Fet quan:* la setmana
   següent hi ha files 41–100 a la base, sense canviar res del que es veu.

**Tanda 2 — ensenyar que creix**

5. Sèrie setmanal de l'índex: visualitzacions totals del catàleg, cançons
   noves i artistes nous, des del 13-04-2026.
6. Pàgina pública `/index` amb les tres sèries i una frase que les llegeixi.
7. Esborrany de l'informe «La música en català el 2026» amb les dades que
   ja tenim (artistes, cançons, comarques, segells). ✋ revisar-ne el to.
8. Publicar l'informe i preparar-ne la nota per a mitjans. ✋ a qui s'envia.

**Tanda 3 — a les portes i l'espenteta**

9. Anàlisi: què distingeix les cançons que entren de les que es queden
   entre el 41 i el 100 (vídeo propi, dia de publicació, col·laboració,
   canal reclamat). Sortida: un document curt amb xifres.
10. Al tauler del gestor: «aquesta setmana has quedat el N; t'han faltat
    X visualitzacions».
11. Llista «què li falta al teu perfil per comptar bé», calculada.
12. Correu setmanal per al gestor que queda entre el 41 i el 60.

**Tanda 4 — segells**

13. Seguiment del pilot (enviat el 26-12 a Propaganda pel Fet!,
    Produccions Blau i Delirics): qui contesta, qui obre la pàgina.
14. Compte de segell: un usuari, molts artistes, aprovats un a un des del
    panell amb un sol clic per artista.
15. Comparar el catàleg de Spotify amb el de Deezer per artista i llistar
    el que no ens arriba.
16. Mostrar-ho al gestor i al segell («no són a Deezer»).
17. Segona tanda de segells: Música Global, Bankrobber, U98, Montebello i
    Guspira. ✋ trobar contacte dels dos últims.

**Tanda 5 — el directe**

18. Model `Concert` i formulari per al gestor (data, municipi, sala,
    enllaç). Surt a la fitxa de l'artista.
19. Agenda pública setmanal i concerts al mapa; exportació en dades
    obertes.
20. ✋ Escriure a Altaveu i a Viasona proposant l'intercanvi.
21. Importar l'agenda cultural de la Generalitat casant títols amb el
    catàleg; revisar a mà les primeres cent coincidències.
22. Taula de festivals (uns 100) a partir de Wikidata; fitxa i mapa.
23. Cartells: quins artistes del catàleg toquen a cada festival, i el
    percentatge de música en català. ✋ curadoria manual, decidir quanta.
24. Calendari de concursos i ajuts (unes 30 convocatòries) i avís als
    gestors quan se n'obre una.

**Tanda 6 — col·laboracions i nexe**

25. Anàlisi: una col·laboració porta més visualitzacions? A qui? Document
    curt amb xifres.
26. «Grups propers» al tauler: mateixa comarca o veïna, mida semblant,
    amics de col·laboradors. ✋ públic o només per al gestor.
27. Directori per comarca.
28. Missatges entre gestors verificats.

**Tanda 7 — abast**

29. Targeta setmanal per artista («aquesta setmana, al lloc N») per
    compartir.
30. Giny incrustable del top per a webs de mitjans.
31. Nota setmanal automàtica el dissabte. ✋ a quins mitjans.

Les tandes 1 i 2 van primer perquè sostenen tota la resta; la 3 i la 4 són
les que donen motius per ser gestor; la 5 és la més llarga i la que més
depèn d'altres.

## 5. Què no farem

- Tops per gènere mentre no sapiguem definir gèneres.
- Res que faci pagar per aparèixer, pujar o destacar.
- Recomanacions que no puguem explicar amb dades pròpies.
- Extreure dades d'agendes que no ens han dit que sí.
- Una xarxa social: la missatgeria és per a gestors, no per a tothom.

## 6. Decisions que són de Miquel

1. Si l'ampliació cap a eines per a artistes i directes s'ha d'escriure al
   manifest (avui diu que «tot el demés és bastida»).
2. Qui parla amb Altaveu i Viasona, i què se'ls ofereix.
3. Quant de temps de curadoria manual s'accepta (festivals i concursos no
   es poden automatitzar del tot).
4. Si les recomanacions de col·laboració han de ser públiques o només per
   al gestor.
