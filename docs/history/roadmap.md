# ROADMAP.md — TopQuaranta

> Estat actual i propers passos. El detall fi viu al `git log` i als
> commits per sprint; la història de Phase 9 (auditoria d'excel·lència)
> al fitxer `docs/history/roadmap.md` (sprints A–J ter).
> Last updated: 2027-01-01.

---

## Estratègia

**Què està obert ara: `docs/product/pla.md`** (27-12): tres fronts fins a
l'abril (la cua de cançons, l'índex muntat i callat, gestors i segells),
un focus per mes i la resta a la nevera. La rutina diària el segueix.

**Estudi de la «baixada» de l'índex (27-12):** de 380.000 a 351.000
visualitzacions setmanals entre agost i desembre. No és públic: els èxits
que fan un any ixen de la mesura (134.000 setmanals acumulades; «Divinize»
sola, 46.000), deu cançons són el 40 % del total (sense elles, pla) i la
música recent està per aprovar. L'índex no es publica encara.

El catàleg d'idees viu a `docs/product/estrategia.md` (proposta del 26-12): la tesi, cinc
línies de treball (mesura, eines per a l'artista, segells, directes,
abast), el roadmap de 2027 i les decisions que són de Miquel.

---

## Fet l'1-01

- **Pàgina `/staff/index`:** l'índex mes a mes, amb la nota del que mesura
  i del que no. Només staff (pla, gener, pas 3).

## Fet el 31-12

- **L'índex per mesos, per a l'staff:** `/api/v1/staff/index/`. Un mes a
  mitges o amb forats no dona total de visualitzacions (pla, gener, pas 2).

## Fet el 29-12

- **L'índex no dona setmanes parcials:** si la base és anterior al detall
  per vídeo (19-08-2026), `visualitzacions` queda buit (pla, gener, pas 1).

## Fet el 27-12

- **El part de la rutina per correu** (#667): la rutina diària envia 1-3
  línies en text pla a staff. Comprovat: ha arribat.
- **Recordatori d'activació** (#668, #669): un correu per compte, als
  comptes que fa entre 7 i 30 dies que no s'han activat.
- **Una cançó compta des de la primera publicació de la gravació.** Abans
  comptàvem la data del llançament de Deezer que havíem ingerit: un senzill
  de l'octubre del 2025 dins d'un disc de l'abril del 2026 era «nou». Ara
  la ingesta pregunta a Deezer per l'ISRC en crear la cançó, i
  `detectar_reedicions --aplicar` corregeix les que ja teníem (360 de
  3.492; 302 passen de l'any i deixen de ser elegibles; 15 eren en algun
  top, entre elles «Les Coses Senzilles» de Ginestà, Catalunya 4). Els tops
  publicats no es toquen. El registre de dates antigues és a
  `/var/log/topquaranta/reedicions-aplicades.txt`.
- **Lot 2 mesurat (27-12, un dia després):** les 20 pàgines de l'any han
  tingut visites humanes des de l'enviament (entre 1 i 7 cadascuna, segons
  `MetricaEsdeveniment`; no sabem separar-ne les nostres) i 2 altes amb
  enllaç (Alba Morena, Leonmanso), cap activada encara. El lot 1 en va fer
  0 de 20. El registre de Caddy només guarda un dia: les IP distintes s'han
  de comptar l'endemà o es perden. Respostes d'Instagram: no mirades.
- **Lot 3, llista preparada i NO enviada** (decidir el 4-1). Dels afins que
  queden quasi cap ha entrat al top enguany, així que el criteri passa a
  ser: al top del 2026, sense gestor, amb Instagram, i de mida que porte el
  compte ell mateix. Rock per Xics, Max Navarro, Tardor, ROMÀNTIC DIMONI,
  Socunbohemio, Ouineta, NAINA, Malifeta, Flashy Ice Cream, Sandra Monfort,
  Maria Jaume, Rudymentari, Quinto, Abril., Fades, Xanguito, Suc i Sopes,
  Plan-et, K-Zu i Júlia Colom. Fora a posta: els grans amb agència (La
  Fúmiga, Miki Núñez, The Tyets, 31 FAM, Doctor Prats…), que toquen pel
  front dels segells. NAINA, Quinto, Maria Jaume i Suc i Sopes perden
  cançons del top el 2-1 pel canvi de dates: millor escriure'ls després.
  Queden 167 candidats amb aquest criteri.
- **Lots 3, 4 i 5 preparats (60 artistes), NO enviats.** Text i enllaç
  personal de cadascú a `data/lots-3-4-5.md` (fora de git: els enllaços
  donen la gestió del perfil; caduquen cap al 25-02-2027; si cal
  regenerar-los, `enllac_reclama --any 2026 <slug>`). Lot 3: el de dalt.
  Lot 4: El Diluvi, Banda Neon, Smoking Souls, Al·lèrgiques Al Pol·len,
  Ivan Herzog, dani6ix & IZZKID, Renaldo & Clara, Ritual Nepal, Sanisidro,
  Maria Hein, Triquell, Tebals, Remei de Ca la Fresca, Markos, Negre, Sofia
  Coll, Nastallat, AnimalPersona, Rokyo, Dan Peralbo i El Comboi. Lot 5:
  Lespurna, Elies Monxolí, Xavi Sarrià, Mar Pujol, Seserino, Ánimos Parrec,
  Marasme, Mushkaa, Sexenni, Faixa, Still Ill, Andreu Valor, Anna Andreu,
  Vittara, Svetlana, Cookah P, Ven'nus, Mon DJ, Llum, Blu Boi. Abans
  d'enviar: comprovar que cap ha passat a tindre gestor.
- **Lot 3 enviat el 27-12 al vespre (19 de 20), un per un i a mida.**
  Cada missatge porta les xifres pròpies de l'artista (setmanes seguides,
  setmanes entre els deu primers, posició d'aquesta setmana quan era
  bona) en lloc del text únic; als que tenen agència a la bio, «i el seu
  equip». No s'ha enviat a Flashy Ice Cream: el compte guardat
  (@flashyicecream) és un compte buit, cal trobar el bo. A NAINA, Quinto,
  Maria Jaume i Suc i Sopes no se'ls diu la posició actual (perden cançons
  el 2-1 pel canvi de dates). A cap conversa hi havia missatges seus:
  només invitacions i mencions automàtiques nostres. Mesurar l'endemà
  (el registre de Caddy només guarda un dia). Lots 4 i 5: pendents, en
  dies diferents per no enviar 60 missatges amb enllaç en una nit.
- **Lot 3 mesurat el 28-12:** les 19 pàgines amb visites humanes (1-5
  cadascuna; les nostres no es poden separar), cap alta per enllaç
  encara. Respostes: K-Zu i ROMÀNTIC DIMONI donen les gràcies, Xanguito i
  Socunbohemio un cor. Res a contestar.
- **Lot 4 enviat el 28-12 al migdia (19 de 20) + Flashy Ice Cream.** El
  compte bo de Flashy és @flashy.icecream (guardat a la fitxa). A mida
  com el lot 3; a més, concert o disc nou de la bio quan n'hi havia. Dan
  Peralbo i El Comboi no l'ha rebut: no accepten missatges de comptes que
  no segueixen (enviat per correu al management de la bio el 28-12, des d'info@). Triquell
  i Nastallat ixen al top balear per col·laboracions (Maria Jaume, Miquela
  Lladó) i així s'ha dit.
- **Lot 4 mesurat el 29-12:** les 21 pàgines amb visites humanes (1-3
  cadascuna), cap alta ni gestor nou. Respostes: Negre, Banda Neon i
  Al·lèrgiques donen les gràcies; AnimalPersona, Ritual Nepal i Markos un
  cor. Res a contestar.
- **Lot 5 enviat el 29-12 (19 de 20).** A mida com els altres. Faixa no
  l'ha rebut: Instagram rebutja l'enviament tres vegades (també amb un
  enllaç nou), sense motiu visible; enviat per correu a la contractació
  de la bio el 29-12, des d'info@. Primeres respostes del lot: Ánimos
  Parrec dóna les gràcies, Seserino un cor. Lespurna (comunicat i concert de comiat) i
  Sexenni («l'últim concert, per ara», 15-1) sense la frase de «quan
  torneu al top». Mesura del mateix vespre: 2 gestors nous per l'enllaç
  (Andreu Valor, activat; Ven'nus, pendent d'activar), totes les pàgines
  obertes (1-6 visites), i gràcies de Cookah P, Mar Pujol, Vittara i
  Ven'nus. Tres cançons d'Aiem ingerides, per verificar. `tq-health`
  marca dos ORPHAN (`detectar_reedicions`, `enllac_reclama`): soroll, per
  netejar.
- **Lots 6 a 11 preparats el 29-12 (105 artistes), NO enviats:**
  `data/lots-6-11.md` (fora de git). Són tots els que queden amb alguna
  setmana al top del 2026, Instagram, sense gestor i sense missatge. Sense
  enllaços: es generen el dia de l'enviament. Dels 12 que no tenien
  Instagram se n'han trobat 9, guardats al perfil i afegits al lot 11
  (114 en total); Drasen i Island Dojo, poc segurs. Queden fora Cucorba,
  Malalts, Família López i Pau Riba (l'Instagram del perfil és del segell).
- **Lot 6 enviat el 30-12 (20 de 20):** de La Fúmiga a Doctor Prats, cada
  missatge amb la conversa rellegida i el text adaptat (SX3, Correllengua
  i Maria del Mar Bonet, a l'equip). Queden els lots 7 a 11 (94). Romàntic
  Dimoni ha compartit la seua pàgina de l'any a les històries. A info@,
  cap resposta nova; els dos ORPHAN de `tq-health` continuen per netejar.
- **Revisió del 30-12 al migdia:** Pesta Puta s'ha donat d'alta pel seu
  enllaç (tres gestors per l'enllaç, dos actius; Ven'nus per activar) i
  LA XICA ha demanat el perfil des del botó de la pàgina (aprovada: el
  correu coincideix amb l'Instagram). Aiem: «PA AMB TOMÀQUET» aprovada,
  «TE VI PERRIANDO» rebutjada per castellà, «Nos ta Kòrsou» desvinculada
  (és d'una homònima que comparteix perfil a Deezer); contestat al
  mànager. #681 (l'índex no dona setmanes parcials) fusionat i desplegat.
- **Lot 7 enviat el 31-12 (20 de 20):** de Guillem Gisbert a Ypnosi, cada
  conversa rellegida abans d'enviar. Queden els lots 8 a 11 (74). Marga
  Rotger (lot 6) s'ha donat d'alta pel seu enllaç, encara sense activar:
  quatre gestors per l'enllaç, dos actius.
- **Lot 8 enviat el 02-01 (18 de 20):** de Joan Bibiloni a Ferran Palau.
  Fora: Lágrimas de Sangre (la cançó, per escoltar) i Summer Ends (el
  compte apuntat no existeix). Queden els lots 9 a 11 (54). Gestors per
  l'enllaç: sis, quatre actius (s'hi sumen A Tercio Pelao i Òscar Briz).
- **Els homònims de Deezer, tancats el 31-12:** segon rebuig automàtic
  (`auto_altre_artista`). Quan un perfil de Deezer té cançons aprovades
  d'un artista de Spotify i tres rebutjos a mà d'un altre, les següents
  d'eixe altre es rebutgen soles; es desfan a `/staff/rebutjos-automatics`.
  Sobre l'historial: 888 decisions, 1 errada. El dia que entra neteja 178
  pendents (Dept 141, Scorpio 13, Crim 3…). El segon «Crim» (Sant Andreu
  de la Barca, sense aprovar) duia l'Instagram del de Tarragona: llevat.
  La pujada de `google-api-python-client` va ací perquè #675 (dependabot)
  no responia ni a `rebase` ni a `recreate`.
- **Aiem aprovat el 29-12:** el mànager (compte creat al novembre) va
  escriure a info@ demanant reclamar el perfil. Estava descartat per
  `auto_no_ppcc`; aprovat amb Deezer 14287613 i Salou, compte vinculat com
  a gestor. Contestat el 29-12. Falta veure què entra de les seues cançons.
- **Pilot de segells, primera resposta (29-12):** Propaganda pel Fet! no
  obrirà perfils (que ho facen els artistes; ens ofereixen la seua
  newsletter de professionals) i pregunta si només mirem YouTube; suggereix
  mirar Spotify. Contestat el 29-12 (sí a la newsletter; només YouTube).
- **Pesta Puta:** ens van escriure pel disc «Bubotes»; contestat el 27-12
  amb l'enllaç personal. Instagram guardat a la fitxa.
- **Pendent:** la pista de YouTube i la fitxa germana només les veu
  l'informe, no la porta; convé tornar a passar `detectar_reedicions` de
  tant en tant. Escoltar «Cuando sale el sol (Live)» (pot ser en castellà).

## Fet el 26-12

**Les portes i l'índex (passets 4 i 5):** `calcular_top` desa les
posicions 41–100 a `TopPortes` (taula a banda; res públic la llig) i
`calcular_index` (cada dia a les 12:00 UTC) ompli `IndexSetmanal`:
visualitzacions de la setmana, cançons mesurades, cançons noves i
artistes que debuten al top. Les visualitzacions només existeixen des de
la setmana del 31-08 (abans no hi ha detall per vídeo). Pendent: la
pàgina pública (passet 6) i decidir com s'explica que la suma també puja
quan aparellem més vídeos.

**Lot 1, un dia després:** uns 15 dels 20 han obert el seu enllaç (IPs
distintes al registre de Caddy; la xifra és aproximada) i ningú s'ha
registrat. Respostes: agraïments (Julen, CAR, a més dels d'ahir). L'embús
és entre veure la pàgina i donar-se d'alta, no en obrir l'enllaç.

**Rutina diària de manteniment (26-12):** tasca al núvol, cada dia a les
06:30, a l'estil de la de Cèrcol. Llegeix l'informe del dia
(`manteniment-routine/brief/`: vídeos dubtosos, crons que no van bé, mida
de les cues), decideix els vídeos quan la prova és clara, mira els crons
malalts al codi, pot obrir com a molt un PR (mai el fusiona ni desplega) i
deixa un comentari al fil de registre de GitHub. Els dubtes que no resol
arriben a Miquel al correu dels matins.

**Un vídeo és d'una sola cançó (26-12):** 165 vídeos de YouTube (143 Art
Tracks i 22 de canals propis) eren a dues o més edicions de la mateixa
cançó perquè l'aparellament comparava títols sense parèntesis; cada edició
sumava la setmana sencera. Tres nivells: la regla
(`ingesta/aparellament_youtube.py`: títol sencer → àlbum que diu YouTube →
durada → primera edició) en va decidir 158; la passada assistida amb
Claude, els 7 restants llegint la descripció de cada vídeo; cap va arribar
a una persona. Ara el descobriment apunta els dubtes
(`VideoPerAparellar`, `/staff/videos-dubtosos`) en lloc de callar, i la
base de dades impedeix que un vídeo sigui a dues cançons. Descartat donar
el vídeo a l'edició més antiga: falla 37 de 89 vegades. **Pendent:**
decidir si es corregeixen les 2 entrades dobles de tops passats (setmanes
del 13-04 i de l'1-06); les edicions que han quedat sense vídeo el
tornaran a buscar soles.

**«Les 25 de hui» també a Spotify (26-12):** la llista permanent de
revisió («Novetats per verificar», 100 novetats per data) passa a ser
«TopQuaranta · les 25 de hui»: les mateixes cançons i el mateix ordre que
`/staff/avui`, entre les que Spotify té (91 % de la cua). Es continuen
sincronitzant les altres sis llistes de triatge. Decidir **des de**
Spotify està actiu (reautoritzat el 26-12 amb el compte «Top Quaranta»):
la llista es diu «TopQuaranta · per decidir» i porta 50 cançons. Escoltant
en ordre, la que s'escolta queda aprovada, la que es treu o se salta queda
rebutjada, i el que hi ha després de l'última escoltada espera. La saltada
es dedueix per posició, perquè Spotify només apunta les escoltes llargues
(una cançó passada al segon 40 no deixa rastre). S'aplica cada dues hores.
**Pendent:** mirar les primeres sincronitzacions; no escoltar en aleatori.

**«Les 25 de hui» (26-12):** entren unes 270 cançons per setmana i, amb
les regles automàtiques, unes 108 necessiten una persona (22 per dia
feiner). `/staff/avui` serveix la ració diària com una llista de
reproducció: fragment d'àudio fresc, «és en català / no ho és / no ho sé»
(tecles A, R, S), primer les que ja tenen vídeo i poden entrar al top, i
sense mostrar la classe del classificador perquè cada decisió sigui una
etiqueta neta. Correu a staff de dilluns a divendres a les 07:15 UTC
(`enviar_les_25`). **Pendent:** veure si l'hàbit s'aguanta dues setmanes;
decidir què es fa amb el correu diari antic.

**Estudi de puntuació única (26-12):** una sola puntuació (àudio + historial
de l'artista) decidiria sola el 71 % a un 99 % d'encert, contra el 54 % de
les regles d'avui; el classificador actual hi aporta molt poc. Detall i
passos (a l'ombra primer) a `docs/product/estrategia.md`, tanda 0. De pas:
la regla de rebuig falla un 1,5 %, no un 0,7 % — la primera xifra comptava
el lot del 20-11, decidit de cop amb un criteri semblant.

**Rebuig automàtic activat (26-12):** una cançó pendent es rebutja sola
quan el classificador la posa a classe C i, a més, l'àudio es detecta en
una altra llengua amb prou seguretat: 0,90 si és anglès i 0,80 per a
qualsevol altra (un llindar de 0,60 per a les llengües llunyanes es va
provar una hora i va rebutjar dues cançons amb títol en català; desfet) (l'anglès entre 0,80 i 0,90 fallava 1 de
cada 48 vegades; les 302 que s'havien rebutjat en aquesta franja han
tornat a la cua). S'aplica dins del recàlcul nocturn
(`recalcular_ml`, 05:45). Auditoria i desfer a
`/staff/rebutjos-automatics` (mostra a l'atzar de 20, amb àudio). El
llindar d'aprovació automàtica es queda a 0,90. **Pendent:** mirar la
mostra cada setmana les primeres setmanes; passada assistida per a les
dubtoses; canviar el correu diari per un de setmanal.

**Prioritat nova (26-12): la cua de pendents.** 3.504 cançons esperen
decisió i el correu diari no es llegeix. Estudi i proposta de dues regles
automàtiques a `docs/product/estrategia.md` (tanda 0); cal la decisió de
Miquel abans d'activar res. Al mateix document: què donen avui Spotify i
Deezer (res d'útil per al top) i les idees obertes, inclosa La Veu.

**Pilot de segells enviat (26-12):** correu des d'info@topquaranta.cat
(pel relleu del servidor, amb còpia oculta a la mateixa bústia) a
Propaganda pel Fet!, Produccions Blau i Delirics, amb la pàgina de l'any
del segell i l'oferta d'un compte per a tot el catàleg. Les respostes
arribaran a info@.

**Pàgina de l'any:** mesos a l'eix de la gràfica i cançons en taula, també
a la pàgina de segell (#646). El selector de top només mostra els tops on
l'artista ha estat. Els passos següents són els «passets» de
`docs/product/estrategia.md` §4 bis.

**Primera alta amb enllaç personal:** Alba Morena (lot 2), 25 minuts
després de rebre el missatge, amb el formulari d'un sol correu. Va quedar
gestora a l'instant; el correu a staff deia «nova sol·licitud» i semblava
feina pendent (arreglat, #644: ara diu «nou gestor amb enllaç personal»).

**Dissenys:** les làmines d'història ja no porten logo a dalt a l'esquerra
(Instagram hi pinta l'avatar i el nom de qui publica) i les targetes de
l'any el porten a la dreta; res més s'ha mogut (#643). La pàgina de l'any
dibuixa una línia per cançó amb selector Global/territoris; el «mes a mes»
continua per àlbum. **Pendent:** la targeta de gràfiques per a compartir
encara és de barres per àlbum.

**Lot 2 enviat (20), amb el text nou** (presentació de qui som + què
guanyen; neutre en nombre, sense «tu/vosaltres»): Bocc, Cactus, Pere Janer
i Tesa (sense la presentació, ja han col·laborat), Leonmanso, Sentonze,
Alba Morena, Alfred García, Amulet, Bexnil, Ceaxe, El Pony Pisador, Ernest
Prana, Gava y Nico, Gavina.mp3, Ginestà, La Colla Pirata, LaFrancesssa, La
Ludwig Band i Mama Dousha. Següents candidats: Marasme, Max Navarro, Mon
DJ, NAINA i la resta de `/staff/artistes/afins` sense gestor. **Abans d'un
lot 3 cal veure si el lot 2 converteix**: si tampoc, el problema és la
proposta (què guanyen), no el text.

**Correu de dijous amb l'avanç del top: descartat per a posicions.**
Provisional de divendres contra oficial de dissabte (cas més favorable):
al top global canvien 5 de 40 cançons, només 11 queden al mateix lloc i
el top 10 coincideix en 8. Serviria com a molt per a un «vas camí d'entrar»
a qui va ben amunt.

**Històries d'Instagram: el logo queda tapat.** La interfície d'Instagram
posa l'avatar i el nom de qui publica dalt a l'esquerra (fins a y≈170 de
1920), just on va el nostre logo (y 96–149); la píndola «SETMANA» queda
davall del botó de tancar i la URL del peu davall de la barra de resposta.
Afecta totes les làmines d'història i les targetes de l'any. **Pendent:**
baixar la capçalera i pujar el peu a la zona segura (≈250 px dalt i baix)
làmina per làmina, mirant cada render.

**Segells:** noms nets («Produccions Blau», «Música Global»…) i portada
quan l'artista no té foto. Càrrega de segells acabada (queden 160 àlbums
que Deezer no resol). Pilot per correu encara sense enviar.

---

## Notes del 25-12 (ja superades en part pel bloc de dalt)

Ordre proposat. Res d'això està enviat.

**1. Mirar què ha fet el lot 1** (20 missatges, 25-12 migdia). Al vespre:
3 enllaços oberts (Alosa, Siderland, Auxili), cap alta. Des de llavors
l'alta és només un correu a la mateixa pàgina (#635) i el bloc de
reclamació té un botó a dalt (#637): cap dels 20 l'havia vist així.
Han contestat donant les gràcies David Cabot, Auxili, Vanks, Enoch Domech
i Siderland; Maria Coma va preguntar què és la pàgina i quin objectiu té
(contestada) — el text antic no ho deixava clar.

**2. Lot 2 per Instagram, amb el text nou** (aprovat en idea, falta el
vistiplau final abans d'enviar):

> Hola! Som TopQuaranta, el top setmanal de música en català. Enguany heu
> estat N setmanes a la llista, amb «X» al lloc Y, i vos hem fet el resum
> de l'any, amb imatges per a compartir a les històries: [enllaç]
>
> L'enllaç és només per a vosaltres: si hi poseu un correu (sense
> contrasenya) passeu a portar el vostre perfil, podeu corregir el que
> estiga malament i vos avisem cada vegada que torneu a entrar al top.
> Bon any! 🎶

Variant en singular per a solistes; sense la presentació per a qui ja ha
col·laborat amb nosaltres. Primer Bocc, Cactus, Pere Janer i Tesa
(col·laboració acceptada + top 2026); després els que ens han escrit i han
estat al top (La Ludwig Band, El Pony Pisador, Ginestà, Alfred García,
Mama Dousha, Alba Morena, Amulet, Bexnil, Ceaxe, Ernest Prana, Gava y
Nico, Gavina.mp3, La Colla Pirata, LaFrancesssa, Leonmanso, Marasme…).
L'enllaç de cadascú: botó «copia l'enllaç» a `/staff/artistes/afins` o
`manage.py enllac_reclama <slug>`. Uns 20 al dia, no més.

**3. Pilot de segells** (cap contacte fet). Pàgina que se'ls envia:
`/segell/<slug>/2026`; llista a `/staff/segells`. Contactes públics,
comprovats el 25-12:

| Segell | Instagram | Correu |
|---|---|---|
| Propaganda pel Fet! (també management i booking) | @propagandapelfet | info@ppf.cat |
| Produccions Blau (treballa amb DiscMedi) | @produccionsblau | info@produccionsblau.com |
| Delirics (segell urbà de Picap) | @delirics | hola@delirics.cat (de la web de Picap, sense contrastar) |
| Música Global | @musica_global | oficina@musicaglobal.com |
| Bankrobber | @bankrobberbcn | bankrobber@bankrobber.net |
| U98 Music (esmenta @biggroovemgmt) | @u98music | — |
| Montebello | no confirmat | — |
| Guspira Records | no trobat | — |

Pilot: Propaganda pel Fet!, Produccions Blau i Delirics, per correu.
Què se'ls ofereix: un compte per a tots els seus artistes (s'aprova a mà,
artista per artista), l'avís setmanal, i dir-los quines cançons seues no
han arribat a Deezer (cas Duplicats). Abans d'enviar: taula de noms
(«Produccions BLAU S.L», «Musica Global» ixen com els escriu Deezer), les
fotos d'artista no ixen a la pàgina del segell, i tornar a mirar xifres
quan acabi la càrrega de segells (`omplir_segells`, 3.339 àlbums pendents
el 25-12 al vespre).

**4. Correu de dijous amb l'avanç del top?** Sense dades per decidir-ho.
Guardat el provisional del 25-12 a
`/home/topquaranta/backups-manuals/provisional-2026-12-25.json` per
comparar-lo amb l'oficial del 26-12 (divendres contra dissabte: el cas més
favorable; si ja balla, dijous queda descartat).

**5. Duplicats.** «Arreu del món» (ISRC ESA092506588, 19-04-2025) i «Fa
olor d'estiu» (ESA092510197, 07-07-2025) són a Spotify, Apple Music i
YouTube però no a Deezer; contestat el 25-12. Si passen un enllaç de
Deezer, mirar-ho. Idea que en surt: comparar el catàleg de Spotify d'un
artista amb el de Deezer per avisar de cançons que no ens arriben.

**6. Errors coneguts sense arreglar:** 143 vídeos de YouTube assignats a
més d'una cançó (3 ja han doblat entrada al top; Siderland arreglat a mà);
la tasca `at` del 25-12 va fallar sense deixar rastre (no fer servir `at`:
llançar amb `nohup setsid tq-run`); botó de compartir sense provar en un
mòbil.

**Fet el 25-12 a Instagram:** història de «SOM» (17:10) i respostes a
Duplicats, Maria Coma, Jordi Santamaria, David Cabot, Vanks, Enoch Domech,
Siderland i Auxili. Interaccions registrades a afins.

---

## Ops 2026-12-25 — Propostes amb enllaç de Deezer i neteja de catàleg

El formulari de propostes accepta l'enllaç de Deezer (també el de
«Compartir») i rebutja un ID que Deezer diu que no existeix; l'enllaç
d'Instagram perd els paràmetres de seguiment en desar l'artista. Daveu
aprovat (pk 55065). Fusionats: Sr.À → Sr. À, Bram's → Brams, En Rick,
Güil, Cecilio G. i Dan Peralbo → Dan Peralbo i El Comboi. Netejats els
enllaços d'Instagram de SAMU, sanrruu i Un de Vint; afegit el de Jordi
Santamaria. SOM (Duplicats) forçada com a cançó del dia amb
`publicar_social --franja vesprada --canco`.

**Pendent:**
- Avant (pk 3128) sí que és el grup valencià (Spotify bo), però portava
  el Deezer, la web, el canal de YouTube i la bio de Last.fm del cantant
  nord-americà homònim. Corregit el 25-12: Deezer 108142582, la resta
  buidada. Falta veure que hi entren les cançons i triar-li gènere (encara
  diu hip-hop).
- Quan l'automerge actualitza la branca d'un PR de dependabot, dependabot
  ja no el pot refer si després hi ha conflicte (#597 va quedar encallat
  i es va aplicar a mà).

### Correus als gestors, unificats (25-12)

Tots els correus transaccionals comparteixen plantilla base, assumpte
«TopQuaranta · …», la variant de la web i cap paraula interna. L'avís
d'entrada al top té disseny propi, diu la cançó i el lloc, i ix sol cada
dissabte a les 09:00 (abans només des del panell). L'alta des de l'API
envia el mateix correu d'activació amb disseny que el formulari.

### Captar gestors: pàgina de l'any i reclamació en un pas (25-12)

Dels 221 artistes que han estat a algun top el 2026, 209 tenen Instagram
i només 2 tenen gestor. Fet: pàgina pública `/any/2026/<slug>` («El 2026
de X als tops», en beta, amb el que li falta al perfil) i alta de gestor
en un pas (enllaç personal per Instagram que verifica en registrar-se;
el botó de la fitxa ja no perd l'artista pel camí).

La pàgina porta ratxa, mesos, evolució setmanal, desglossament per top i
dues targetes d'història per a compartir (xifres i gràfiques; les gràfiques, amb un color per àlbum, #632).

**Segells (25-12):** pàgina pública `/segell/<slug>/<any>` («El 2026 de X
als tops», només cançons publicades amb el segell) i llista a
`/staff/segells` (segells amb dos artistes o més, per artistes al top).
Un segell és el conjunt de textos `Album.label` que es normalitzen al
mateix slug; no hi ha model. Amb un terç dels àlbums carregats: Música
Global, Produccions Blau i Montebello tenen 5 artistes al top; Delirics 4;
U98, Propaganda pel Fet! i Guspira 3. **Pendent:** pilot per correu a tres
segells (text redactat, no enviat); aprovar-los artista per artista;
agències de management (no hi ha dades: caldria traure-les a mà).

**Captació de gestors, segona tanda (25-12, #635 #636):** amb l'enllaç
personal l'alta es fa a la mateixa pàgina de l'any només amb el correu
(sense contrasenya; la bio, si falta) i hi ha un botó a dalt que hi porta;
qualsevol usuari pot demanar-se un enllaç de contrasenya nova des de
l'accés. A `/staff/artistes/afins` cada artista sense gestor porta el seu
enllaç personal per copiar (per contestar quan ens escriuen). La fitxa
mostra «Gestionat per l'artista». `omplir_segells` (02:45) porta el segell
de cada àlbum. La història de «SOM» va eixir a les 17:10 (registrada com a
franja `extra`). **Pendent:** lot 2 (primer Bocc, Cactus, Pere Janer i
Tesa, que han acceptat col·laboracions i han estat al top; després els que
ens han escrit); mirar quins segells concentren més artistes quan acabi la
càrrega; targeta setmanal per artista per al correu de gestor. L'«avanç del top» per
a gestors no existeix: el correu ix dissabte 09:00 i el top global es
publica a xarxes a les 09:30 (dilluns i dimecres, només territorials).

**Siderland, «Tutu Turú» (25-12):** l'original i la versió amb Paula Koops
compartien el mateix vídeo de YouTube i entraven totes dues al top amb les
mateixes visualitzacions. Historial passat a l'original (29031), la versió
(37263) desactivada; 6 files duplicades de tops passats eliminades (còpia a
`/home/topquaranta/backups-manuals/`). **Pendent:** hi ha 143 vídeos
assignats a més d'una cançó (3 ja han doblat entrada al top); cal que un
vídeo només compti per a una cançó. El lot 1 després de
5 hores: 3 de 20 han obert l'enllaç, cap alta.

**Lot 1 enviat per Instagram (25-12), amb l'enllaç personal:** Umbert, Low
Kost, Car, Gran Amant, David Cabot, Auxili, Pinka, Anna Ferrer, Noelia
Llorens «Titana», Siderland, Mel i Sucre, Sopa de Cabra, Maria Coma,
Vanks, Enoch Dmk, Pèl De Gall, Alosa, Bèrnia, Julen i Duplicats (20). Els
enllaços caduquen als 60 dies.

**Pendent:** mesurar el lot 1 (altes amb `dim1=enllac` i gestors nous)
abans d'enviar el següent; queden 32 artistes dels 52 propers i uns 155
més amb Instagram. Previsualització de l'enllaç (la pàgina no té
metadades pròpies per a xarxes). A Siderland «Tutu Turú» ix dues vegades
(senzill i disc són dues cançons al catàleg).

### Avisos nous als gestors (25-12)

Set avisos sobre l'artista, tots amb registre comú (`AvisEnviat`) perquè
ningú reba dues vegades el mateix: entrada a qualsevol top, número 1,
fites de setmanes, primera entrada per a qui el va proposar (si no n'és
gestor), cançons aprovades o rebutjades (amb nota si eixiran a novetats),
mencions i invitacions d'Instagram, perfil incomplet (una sola vegada) i
resum de l'any (30-12). «Estrena detectada» no és un correu a banda: va
dins del de cançons aprovades.

### Tops per gènere: avaluat i aparcat (25-12)

Decisió de Miquel: de moment no, perquè no tenim manera fiable de definir
gèneres. El codi no és l'obstacle (la puntuació no depén del territori);
ho són les dades:

- Només l'artista té gènere, i només 797 de 2.471 aprovats (32 %). Ve de
  les etiquetes de Last.fm, congelades. El 63 % de les cançons que
  puntuen una setmana són d'artistes sense gènere.
- Deezer dona gènere per àlbum a quasi tot, però groller («Pop» per
  defecte) i canvia entre llançaments del mateix artista en 30 de 50.
- Amb les etiquetes d'ara, un top 10 d'electrònica, hip-hop, cantautor,
  punk, jazz o reggae ix amb quatre o cinc artistes; metal, ska, indie i
  hardcore no tenen gruix. Pop, folk i rock s'assemblen massa al top
  general, i no interessen.
- Si es reprén: top 10 (no 40), només gèneres alternatius, primer a la
  web dins `/genere/<slug>`; les xarxes són la part cara. No obligar els
  gestors a posar gènere.

## Ops 2026-12-22 — El model sobreviu als salts de scikit-learn

El 21-12 el salt de scikit-learn a la 1.10 va deixar el model illegible
i `obtenir_novetats` va fallar una vegada, fins al reentrenament nocturn.
Ara la càrrega degrada a l'heurística i `tq-deploy` reentrena en segon
pla si el model no carrega net (#618). El pas del deploy no té test
automàtic i encara no s'ha disparat mai en producció.

**Pendent:**
- Avant (pk 3128) està enllaçat al Deezer 798, un cantant nord-americà;
  Neu al Carrer ha de passar l'enllaç bo. El segell proposarà Llebra i
  Tarongers (Deezer 401105681) des del formulari.
- Tantrist i Drac no han contestat la invitació.
- Dependabot #597 (google-api-python-client) espera que el recree.

## Ops 2026-12-21 — gunicorn 27 i repàs dels DM d'Instagram

gunicorn 27.0.1 (#556) fusionat i desplegat; `tq-health` en verd. El
`sweep` de dependabot ha fusionat sol la tanda del 21-12.

DM d'Instagram: repassades les converses de les últimes 9 setmanes i
contestades les 49 que tenien l'últim missatge d'ells (quasi tot
mencions en stories), cada una amb un text propi i la dada del top o
del catàleg que tocava. No s'han contestat els tancaments («Gràcies!»,
un emoji) ni Crea Music (conversa ja tancada).

Convidats al catàleg (proposta a `/compte/artista/proposta`, o que ens
diguen municipi + enllaç de Deezer i els afegim): **Tantrist** («Si
m'aTRAPa»), **Drac** (versió de «L'estaca» amb Titana) i **Neu al
Carrer**. Si contesten amb les dades, cal crear-los.

Resposta a Jordi Sarrà Moyano enviada per la bústia interna (missatge
pk 9, amb avís per correu): «L'escalf de la gent gran» ja era al
catàleg.

Jordi Santamaria (pk 4289) no té l'Instagram enllaçat:
`@jordisantamaria1414`.

### Artistes afins: proximitat i repàs de la bústia (21-12)

`/staff/artistes/afins` s'ordena ara per una xifra de proximitat (cada
interacció val el seu pes i en perd la meitat cada 180 dies) i ensenya
l'última interacció. `SenyalDM` és una fila per artista i dia, i la
importació suma sense doblar (#614).

L'API de Meta no ho pot alimentar: l'app té els permisos de missatges i
comentaris, però en mode desenvolupament amaga les dades de tercers, i
obrir-ho demana verificació d'empresa i revisió de l'app. Decisió del
Miquel: s'alimenta amb repassos de la bústia fets amb el navegador.

Primer repàs fet el mateix dia: 100 converses llegides, 43 files noves
(del 21-11 al 21-12) per a 27 artistes. A producció: 134 files, 110
artistes amb senyal de bústia.

**Com es fa un repàs:** en una sessió amb Chrome obert a Instagram, es
recorren les converses, es compten per dia les mencions, els missatges i
les reaccions de cada compte (mai el text), s'hi afigen els «m'agrada»
i comentaris del panell de notificacions, i es carrega amb
`importar_senyals_dm` (`@handle` o nom). Repetir dies ja carregats no
dobla.

**Pendent:**
- Els «m'agrada» i comentaris es lligen d'`instagram.com/notifications/`
  (#616, primer repàs el 22-12): la web només n'ensenya els últims tres
  dies i, quan són molts a una publicació, només dona dos noms («i
  altres»). Per a tindre'ls tots caldria obrir la llista de cada
  publicació.
- Dos artistes no casen pel handle: Jordi Santamaria (pk 4289) no té
  Instagram enllaçat (`@jordisantamaria1414`) i l'URL d'Un de Vint porta
  un paràmetre de seguiment. S'han importat pel nom.
- El repàs es va aturar a les 100 converses més recents; les més velles
  de cinc setmanes ja eren a l'exportació del 20-11.

## Sprint 2026-12-14 — Dues alarmes que no deien la veritat

Repàs d'estat: tot en verd excepte dues coses (#602, vegeu LESSONS).
`tq-health` cridava «Spotify Premium CRIT» des del 13-12 perquè Spotify
ja no torna `product` a `/v1/me`; les playlists sincronitzaven bé. I
l'automerge de dependabot no arrencava des del 3-12 (GitHub bloqueja
`pull_request_target` als repos públics): 8 PR verds aturats. Ara és un
sol `sweep` amb `schedule` + `workflow_run`; en fusionar-se va activar
l'auto-merge dels 7 PR que no són salt major.

El mateix dia: `LASTFM_API_KEY` i `LASTFM_API_SECRET` fora del `.env`
(còpia a `secrets-backup/.env.backup-20261214-151215`; `senyal.log` ja
havia rotat i la clau no és a cap log). Django 6.0.11 desplegat per
l'automerge.

**Termes nous de Spotify for Developers** (en vigor el 7-01-2027,
llegits el 14-12; no és consell legal). L'app cau sola al nivell
Personal («personal, non-commercial project», propietari amb Premium).
Tres punts xoquen amb el que fem:
- Guardar metadades de Spotify de manera permanent (Terms IV.3.1.1:
  només còpia temporal i imprescindible). `enriquir_spotify*` desa IDs,
  ISRC i metadades.
- Fer-les servir en un model (Terms IV.2.1.1, Policy III.14: ni
  entrenar ni «ingest»). El classificador té features de Spotify
  (migració 0079).
- Policy III.13 prohibeix analitzar contingut de Spotify per a «derived
  listenership metrics»; el top no en llig, però les playlists són el
  top.
Les playlists pròpies i els enllaços «escolta a Spotify» (amb atribució)
semblen dins del nivell Personal; si un lloc públic compta com a
«personal» no queda clar.

**Pendent:**
- **Decidir què es fa amb l'enriquiment de Spotify i les seues features
  al ML** abans del 7-01-2027. Mentre no es decidisca, no val la pena
  reprendre els 6 artistes a mitges pel límit de Spotify.
- Les 5 fusions (Bram's 14122 → 3064, En Rick 3971 → 6463, Güil 2486 →
  4266, Cecilio G. 6487 → 5025, Dan Peralbo 16296 → 2950) segueixen
  quadrant, però es fan des del panell amb 2FA. Cecilio G. 6487 porta un
  Deezer ID distint (13810865): mirar que siga ell abans.
- «Recalcular un top no buida la memòria cau» (28-11): la del top és de
  5 minuts (`cache_for_anon(300)`), i les de la portada d'una hora; no
  cal `reload` si es pot esperar.
- La cua de cançons creix (3.224 pendents; 0 decidides la setmana del
  7-12).

## Sprint 2026-12-03 — Last.fm tanca l'API i el top passa a YouTube

L'1-12 Last.fm va limitar tota l'API de lectura a claus amb Pro (error
33). Dos dies de 403 amb l'estat en verd; l'avís va arribar per
`tq-health` (27.034 errors). **Decisió definitiva: Last.fm s'ha acabat.**
No es paga el Pro, no es demana exempció, no se'ls escriu. Els tres
crons queden fora i l'algorisme ignora una font que fa més de 3 dies que
no diu res (ADR-0018, LESSONS, #581). Docs, instruccions i textos
públics passats a YouTube el mateix dia.

Mesurat amb dades de l'1-12: sense Last.fm, CAT i VAL conserven 35 de 40
cançons i el número 1; BAL en canvia 12, però el seu pes de Last.fm era
«Khimera» (4 oients, 576 escoltes/setmana, 8 visualitzacions) i un doble
compte de l'àlies principal que venia del maig.

El mateix dia es va retirar el codi (#583–#586): l'algorisme llig només
YouTube (comprovat en producció: mateix top, puntuació idèntica, abans
i després), fora les set ordres, el client, la pàgina `/staff/senyal`,
la gestió d'àlies a staff i al portal d'artista, i les seccions de
comparació amb Last.fm de l'informe diari. El mapa, l'ordenació per
popularitat i la sonda social passen a visualitzacions de YouTube.

I s'esborren les dades que ja no llegia ningú (#590, #591): la taula
`SenyalDiari` (652.091 lectures, 165 MB), la d'àlies, `lastfm_nom`, les
estadístiques d'oients i tres camps de configuració. Abans, tot arxivat
al servidor: `/home/topquaranta/archive/senyaldiari-lastfm-2026.csv.gz`
i `/home/topquaranta/backups/lastfm-retirat-20261203/`.

També el 3-12: des del 5-11 no s'aparellava cap cançó nova amb el seu
Art Track (YouTube va deixar de llistar els canals Topic; vegeu LESSONS).
Ara es busca cançó a cançó dins del canal Topic. La cua (unes 1.400
cançons sense Art Track) es buida de la més nova a la més vella, unes
60 per nit.

6-12: a aquell ritme la cua baixava 30 cançons netes per nit (1.261
pendents, de 303 artistes). Ara la cerca és per artista: una sola cerca
sense títol llista els 50 vídeos més nous del canal Topic i aparella
totes les seues cançons pendents; només un canal que omple la pàgina es
pregunta cançó a cançó. Provat amb 33 cançons d'un artista per 100
unitats.

**Pendent:**
- Es continuen usant, congelats: `lastfm_bio_*`, `lastfm_tags` i
  `lastfm_image_*` (bio i imatge de reserva, gènere) i
  `ArtistaLastfmSimilar` / `nb_similars_lastfm` (ordre de la cua de
  pendents). El panell de Last.fm de la fitxa d'artista es queda en
  lectura per a poder esborrar les dades d'un homònim.
- Les estrenes entren al top la primera setmana si el seu Art Track
  s'ha publicat fa menys de 7 dies (compta el comptador sencer). Un
  videoclip del canal propi no té data de publicació guardada i
  continua esperant els 4 dies de línia base.
- `netejar_pendents_no_ppcc` descarta els pendents sense cançons,
  municipi ni similars; sense Last.fm cap pendent nou tindrà similars,
  així que tots els que ningú tria en una setmana desapareixen.
- Unes 110 cançons de CAT, 17 de VAL i 1 de BAL només tenien senyal de
  Last.fm: enllaçar-los vídeo és l'única manera que compten.
- `senyal.log` del servidor guarda la clau de Last.fm dins les URL dels
  reintents (2 i 3 de desembre), i `LASTFM_API_KEY` segueix al `.env`.

## Sprint 2026-11-28 — Una reedició del 2003 als llocs 1, 2, 3 i 5

«Morfina (Versió extesa)» de Lax'n'Busto va entrar el 27-11 i el top de
l'endemà la va cobrar com a estrena amb una sola lectura de Last.fm
(vegeu LESSONS). Ara l'any de l'ISRC compta com a evidència d'edat
(#573).

El top de la setmana del 23-11 **es va recalcular** el mateix dissabte a
les 18:25 UTC (decisió del 28-11, al contrari que el 14-11): setmanal,
provisional, playlists setmanals de Spotify i esborrany del butlletí
(reescrit a mà damunt del pk 27). El `LocMem` de l'API pública servia el
top vell fins que es va recarregar gunicorn.

Les publicacions del matí amb el top dolent es van esborrar el mateix
dia: Mastodon, Bluesky i Telegram per l'API; el post i les 8 stories
d'Instagram a mà des del web. Les cinc files de `SocialPost` queden
com a `omes` amb una nota.

**Pendent:**
- L'API d'Instagram no deixa esborrar publicacions («Unsupported
  delete request»): el botó d'eliminar del panell no funciona per a IG.
- Una reedició amb ISRC nous (remasterització) segueix depenent de la
  segona lectura: el top del dissabte la pot cobrar si entra el
  divendres.
- Recalcular un top publicat no buida la memòria cau de l'API: cal
  `systemctl reload topquaranta-web` a mà.

### Ronda d'Instagram (28-11)

Dels 156 artistes aprovats amb cançons vives i sense Instagram, 115 no
tenien ni suggeriment. Cerca a Viasona, Bandcamp i webs pròpies: 36
handles. Els 11 enllaçats des de la web, el Bandcamp o el Linktree del
mateix artista s'han aplicat per consola; els altres 25 (una sola font,
quasi sempre Viasona) queden com a `instagram_suggerit` a la cua. Per a
79 no ha eixit res: la cerca web general torna soroll per a artistes
tan menuts.

Municipis que no quadren amb Viasona, sense tocar: El Pianista
(València / Sant Sadurní d'Anoia), Julivert (Torredembarra / la Seu
d'Urgell); el «Fauna» de Viasona és de Falset, no de Mollerussa.

## Sprint 2026-11-25 — La memòria cau de Deezer seguia l'ID antic

Benitozz tenia l'ID de Deezer bo des del 13-06, però `deezer_nom`
(«BENITO») i els 126 àlbums eren del perfil antic: només s'omplien en
resoldre l'ID per primera vegada i el classificador els llegia. Ara
cada visita P3 d'`obtenir_novetats` els reescriu (#571); la resta
d'artistes es posa al dia sola en 24 h.

Aprovada per consola la sol·licitud de gestor de Benitozz (no consta a
`StaffAuditLog`).

**Pendent:**
- Spotify torna a donar 429 al cron de matinada (22-11: 79.009 s; 24-11:
  6.690 s, a `/tracks/{id}`): els 6 artistes a mitges segueixen parats.
- Disc al 81 % (7,1 G lliures).
- Dependabot oberts: gunicorn 27 (#556, salt major) i markdownify (#569).

## Sprint 2026-11-20 — Ronda de catàleg a mà

Feta per consola a producció (consta a `HistorialRevisio`, no a
`StaffAuditLog`): 257 artistes aprovats (catàleg: 2.462) i unes 2.040
cançons decidides (10 aprovades, la resta rebutjades). La cua de cançons
va baixar de 2.736 a 703 i torna a pujar amb les dels artistes nous
(1.795 a la vesprada). Andorra passa
d'1 a 11 artistes, l'Alguer d'1 a 6, Catalunya Nord d'1 a 14, Franja de
0 a 2. Vegeu LESSONS per als 18.000 descartats.

**Fonts que funcionen** per a trobar artistes que falten:
- Llistes setmanals d'Enderrock (`descobrir_enderrock`, manual).
- Viasona: fitxa per artista i llista per comarca
  (`/grups/comarca/<slug>`) amb municipi. L'enllaç de Deezer de la fitxa
  falla un 27 % (36 de 132) i el municipi alguna vegada (Uramexi Army,
  Valtonyc): no s'apliquen sense verificar.
- API d'Illa Sonora (`/api/grups`, `/api/init`): 226 grups en català.
- ISRC de Spotify → `api.deezer.com/track/isrc:<isrc>`: troba el perfil
  bo de Deezer encara que hi haja homònims.
- LRCLIB descartat: 3 lletres de 36 consultes.

**Spotify, mesurat:** `/artists/{id}/albums` i `/albums/{id}/tracks`
responen 200 amb la nostra app; l'ISRC només ve a `/tracks/{id}` i el
preview ve sempre buit (Whisper no tindria àudio). Unes 300 peticions en
una hora van donar 429 amb `Retry-After: 8512`.

**Pendent:**
- ~85 artistes freqüents a Enderrock sense municipi enlloc (Som Mainada,
  La Veu del Bosc, Maken Row, Ssanxxo, Ningú, Lleras…).
- «ONLINE» de Car (pk 42323): Whisper es 0,51 / ca 0,19; cal escoltar-la.
- 43 aprovacions amb el municipi de Viasona sense contrastar amb la
  cançó (segona passada del 20-11).
- 6 artistes a mitges pel límit de Spotify: J. Máñez (Sueca), Adéu
  Varsòvia (Vic), Claró (Barcelona), Orxata Sound System (València),
  Marc Gairí (Lleida), Joan Marcià (Cambrils).
  No abans del 21-11 a les 13:30 UTC: el segon intent (20-11, 16:18 UTC)
  va rebre un altre 429 a `/artists/{id}/albums` amb ~21 h d'espera. El
  pont a mà no és fiable: cada crida dins del càstig l'allarga.
- Fusions des del panell (el pendent té àlbums o cançons): Bram's 14122
  → Brams 3064, En Rick 3971 → 6463, Güil 2486 → 4266, Cecilio G. 6487 →
  5025, «Dan Peralbo» → «Dan Peralbo i El Comboi» 2950.
- Possibles homònims, no tocats (municipi diferent): Lluc 3779 (la
  Ràpita) / 2409 (Cardedeu), Llum 4350 (Alcoi) / 2875 (Mataró), Crim
  3663 (Sant Andreu de la Barca) / 2908 (Tarragona).
- 5 algueresos del CantAlguer sense Deezer ni Spotify.

## Sprint 2026-11-19 — Token de Spotify revocat

Spotify va revocar el refresh token el 18-11 (`invalid_grant`): playlists
sense sincronitzar des de les 09:15 i `enriquir_spotify*` en FAIL. El
cron de playlists eixia en verd; ara falla si alguna sincronització
falla (vegeu LESSONS). `tq-run shell` ja no deixa un estat ORPHAN.

Reautoritzat el 20-11 a `/staff/social/spotify/`; les 12 playlists
diàries tornen a sincronitzar.

## Sprint 2026-11-16 — Un directe del 1991 al número 1

El top del 14-11 va posar «Tinc fam de tu (Mercat de Música Viva Vic
1991)» de Lax'n'Busto (pk 41287) al número 1 de CAT i del Global amb les
10.953 escoltes de tota la vida de l'original (vegeu LESSONS). Dues
guardes: la del comptador parat passa a «quasi parat» (creixement < 5 %
entre lectures) i un parèntesi final amb any compta com una altra
gravació al reintent de Last.fm.

El top publicat del 14-11 es deixa com va eixir (decisió del 16-11): no
es recalcula ni es republica.

## Sprint 2026-11-07 — Sol·licituds fàcils d'aprovar

- **Aprovar sol·licituds de revisió en un clic**: botó «Aprovar totes» al
  workbench i enllaç signat «Aprovar-les totes» al correu a l'staff.
- **Comentaris a les sol·licituds**: a la fitxa de proposta i de revisió,
  conversa amb l'usuari via la bústia `admin` (li arriba als missatges).
- **Fusionar proposta** ara aprova també l'artista descartat per la neteja
  no-PPCC (cas sanrruu: pk 49032, Deezer 240715781, aprovat a mà el
  mateix dia i avisat per missatge intern).
- Ill. (#5) i Un de Vint (#6) aprovades (aquesta, amb «Aprovar totes» ja
  desplegat, malgrat Whisper `es` 0,79).
- #548: el crèdit de «Novetats singles» repetia l'artista de l'àlbum i
  perdia el de la cançó (Pols d'estrelles, Els Rilis).

DM d'Instagram (creamusicbcn, nilcanals, esgleyes, oiyupmusic) respostos.

**Pendent d'aquest fil:** Esgleyes (Deezer 300510221) no és al catàleg
fins que faça la proposta.

## Sprint 2026-10-30 — Dos missatges d'Instagram

Umbert (@jjumbert, BAL) demana la «cançó del dia» de «La Nit de les
Ànimes» per a la Nit de les Ànimes mallorquina (30-10 → 1-11). L'escala
de la sonda l'exclou fins al 12-11 (invitació caducada d'agost), així
que `publicar_social --franja <mati|vesprada> --canco <id>` força la
sonda a una cançó concreta (esglaó 0 a les metadades; #541).
@curialoficial avisa que «Aigua Negra» no és seua: Deezer fusiona Cürial
(CAT) i Curial (VAL, folk metal) sota un sol artista; vegeu LESSONS.

Fet el mateix dia: Curial creat (pk 53596, VAL, Alzira, @curialfolkmetal,
aprovat sense àncora Deezer perquè l'ID 55387482 és compartit), «Aigua
Negra» i «Els Amants de la Murta» reassignats, invitació 194 a
@curialoficial esborrada; sonda d'Umbert publicada a la vesprada
(story 18153966334545115, esglaó 0).

**Pendent d'aquest fil:**
- Les properes estrenes de Curial tornaran a entrar com a Cürial fins que
  la distribuïdora separe el perfil de Deezer: reassignar l'àlbum des
  del panell quan passe. Demanar-ho a @curialfolkmetal.
- Respondre els dos missatges d'Instagram (esborranys a la sessió).

## Sprint 2026-10-23 ter — El gestor sap quan li entren cançons

SAMU (Barcelona, proposta d'usuari) té el Deezer fusionat amb dotzenes
d'homònims: 103 discos de l'últim any, 101 rebutjats sencers a mà abans
que entrara cap cançó. El gestor no se n'hauria assabentat mai: cap
correu avisava de cançons noves pendents. Ara `avisar_gestors_novetats`
(cron 07:30) envia a cada gestor verificat les cançons pendents creades
des de l'últim avís (stamp `UserArtista.avis_novetats_at`, migració
0024), amb dues peticions: demana revisió si són teues, avisa'ns si no
ho són. Tests a `comptes/tests/test_avis_gestors_novetats.py`.
També: el workflow de dependabot posa la branca al dia abans de
fusionar i repassa els PR oberts cada 6 h (#537); quatre PR verds
encallats fusionats a mà; Un de Vint i Tramuntana aprovats amb els seus
gestors; publicació de Clara publicada.

**Pendent d'aquest fil:** SAMU encara no ha demanat la gestió del seu
artista; quan ho faça, aprovar-la i el correu li arribarà. Demanar-li
que la distribuïdora li separe el perfil de Deezer.

## Sprint 2026-10-23 — El correu de YouTube passa a ser el brief diari

Primer matí amb els tres calaixos i el Miquel demana dues coses: poder
aprovar o rebutjar una cançó des del correu mateix, i que el correu
deixe de ser «de YouTube» ara que el senyal ja està normalitzat. Fet:
assumpte `Brief diari · dd/mm · N cançons · M artistes · T tasques`,
un bloc nou de tasques pendents amb els comptadors del panell
(`comptadors()` a `dashboard.py`, compartit), i a cada cançó el botó
«Aprovar» d'un clic (`web/api/staff/correu.py`: token signat per
cançó, 14 dies, només amb la sessió de l'staff oberta). «Rebutjar» no
és un clic: porta a la fila del panell, perquè rebutjar té una segona
decisió dins (cançó, àlbum o artista). L'ordre del correu: tasques,
cançons, artistes, i després tot el de YouTube. La comanda conserva el nom
`enviar_informe_youtube` i la línia del cron. Tests a
`test_correu_accions.py` i `test_brief_tasques.py`, verificats contra
4 mutacions.

Segona volta el mateix dia: el bloc de tasques només duia comptadors,
i el Miquel vol veure QUÈ espera (nom de la proposta, de qui, on
decidir-ho; títol de la publicació…), cinc files per cua i «… i N més»,
més un bloc d'usuaris nous de l'última setmana amb si han activat el
compte i acabat l'onboarding (el forat de maig s'hauria vist ací en una
setmana). Les dues propostes del dia (Un de Vint, Callosa de Segura;
Tramuntana, Olocau) aprovades a mà amb lletres en català confirmades,
i la publicació de Clara publicada.

Gioba Fellini: onboarding fet, canal de YouTube propi desat a mà
(`@giobafellini` → UC…), 8 cançons importades, 1 autoaprovada per
Whisper. Duplicats avisen d'un tema balear amb Sr. À (eivissenc, és el
primer de la cua de pendents, amb Deezer) i Suc i Sopes.

**Pendent d'aquest fil:** aprovar Sr. À quan sapiguem el municipi
d'Eivissa.

## Sprint 2026-10-22 bis — L'onboarding estava mort des de maig

Gioba Fellini va escriure per Instagram que el compte «es bloqueja al
verificar»: primer era el segon clic a l'enllaç d'activació (#531), però
després de dins tampoc no passava de «Carregant…». `OnboardingPage.jsx`
demanava `/comunitat/perfil/`, renombrat a `/compte/perfil-usuari/` el
2026-05-04, i s'empassava el 404. Els 21 comptes registrats des de
llavors no han acabat mai l'onboarding. Corregit el path i afegit
`web/tests/test_spa_endpoints_existeixen.py`, que resol contra `urls.py`
cada endpoint literal que el SPA crida. Lliçó a `docs/LESSONS.md`.
De pas: Gioba Fellini (Barcelona, Deezer 121802452) aprovat a mà i
vinculat al seu compte com a gestor.

**Pendent d'aquest fil:** cap. Amb el fix desplegat, correu d'excuses i
avís als 21 usuaris encallats el mateix 22/10 (21 acceptats per Brevo).
El cron de les 23:00 ja va importar 3 discos i 8 cançons de Gioba Fellini.

## Sprint 2026-10-22 — El correu diari també reparteix els artistes pendents

El calaix de cançons del 15/10 deixava fora l'altra cua: 7.072 artistes
pendents que ningú mira. El correu de les 07:00 porta ara un segon
calaix davall d'aquell, «Els 10 artistes pendents de decidir d'avui».
No hi ha nota ML per artista, així que l'ordre és el de la cua de
`/staff/pendents` mateixa, treta a `cua_pendents()` perquè la lligen el
panell i el correu: propostes d'usuari, cançons verificades i, de
desempat, afinitat Last.fm (abans el desempat era el nom, i amb set mil
files a zero la cua obria cada dia per la lletra A). Cada fila diu
localitat, si té Deezer ID o MBID (sense cap dels dos no es pot
aprovar), similars Last.fm, verificades i propostes, i enllaça a
`/staff/pendents` filtrat fins a la fila. Cap estat nou. Tests a
`analytics/tests/test_informe_yt_artistes_pendents.py`.

## Sprint 2026-10-15 — El correu diari també reparteix les pendents d'aprovar

El Miquel ho havia demanat el 18/09 i la sessió va derivar cap al ML:
el brief diari de revisió va quedar com a punt 5 pendent i no es va fer.
Ara el correu de YouTube de les 07:00 porta un calaix nou, «Les N cançons
pendents d'aprovar d'avui», davall de les recerques. N ix de la fórmula
que el panell `/staff/estat` ja feia (entrades setmanals robustes menys
les que caduquen soles, entre set; 11 el 18/09), treta a `flux_cancons()`
perquè la lligen els dos i no se'n facen dues còpies. Les files són les
`pendents()` de més `ml_confianca`, que `recalcular_ml` acaba de
repuntuar a les 05:45, cada una amb la nota ML, la de Whisper si n'hi
ha, i l'enllaç a `/staff/cancons` filtrat fins a la fila. Cap estat nou:
una cançó mirada i no decidida torna demà. Tests a
`analytics/tests/test_informe_yt_pendents.py`.

## Sprint 2026-09-26 — El top mesurava mig catàleg i no ho sabíem

El Miquel reportava massa moviments sospitosos d'entrar directament al
#1. L'origen no era l'algorisme: era que la meitat del catàleg no es
mesurava. `descobrir_youtube` només encuava artistes **sense** canal
Topic, així que un artista es resolia una vegada i no hi tornava mai, i
tot el que publicava després es quedava sense Art Track. De les 101
cançons estrenades des que YouTube és senyal i encara sense carril, 98
eren d'artistes ja resolts. Cobertura de carril: 24 % a les estrenes de
menys de 30 dies contra 86 % a les de més de 90, i 0 de les 181 files
publicades al top-40 sense carril.

Les dues cares al rànquing: les 7 entrades al top-3 des de fora del
top-40 cauen totes damunt del dia que el carril fa 7 dies (Els Amics de
les Arts va entrar al #1 de CAT el primer dia en què la cançó podia
tindre delta setmanal), i les cançons sense carril queden **fora** del
top de colp, no baixen — 11 casos en dues setmanes, els 11 a zero.

Corregit amb un tercer pas barat (`_amb_topic_pendent`, la llista de
pujades ja està desada → `COST_LIST`, mai un `search.list`). Primera
passada: 143 cançons aparellades, 975 unitats de 9.000. Cobertura
d'estrenes 24 % → 68 % i estable una setmana després.

Pel camí, tres coses més:

- **Cucorba.** Tretze cançons infantils dels 80 reeditades de colp amb
  data del dia; el comptador de Last.fm clavat a cada foto i la branca
  de llançament fresc el cobrava com a setmanal. Cinc al top-40 balear
  (#1, #4, #9, #25, #40) amb zero escoltes. Les dues guardes existents
  —homònim més antic, data de l'Art Track— són inferències sobre el
  mateix fet; ara es llig directament: dues lectures iguals no són una
  setmana d'escoltes. Recalculada la setmana del 21-09 (el #1 balear
  passa a La Fúmiga); la resta de l'històric, intacte per decisió.
- **`config_snapshot` desava 8 dels 14 coeficients.** Faltaven els dos
  que decideixen en quines unitats està `weekly_plays`, i això va costar
  un diagnòstic sencer equivocat: `youtube_pes_escolta` va passar de
  1000 a 10 entre el 29-08 i el 05-09 i els snapshots del 17-08 i del
  21-09 són idèntics. Es va haver de reconstruir per aritmètica sobre
  una cançó d'un sol carril. El test llig `algorisme.py` i exigeix que
  tot coeficient que es llija estiga desat.
- **El sostre suau s'ha arreglat sol.** El genoll es deriva de la
  mediana de 10 setmanes de `weekly_plays`, i eixa columna va canviar
  d'escala dues vegades; a CAT va saltar de 1.869 a 13.065 en una
  setmana i a 27.471 la següent, en sortir de la finestra les setmanes
  d'abans de YouTube. Avui no comprimeix res del top català. A VAL i BAL
  sí (La Fúmiga 8.234 → 2.819 a BAL).

**Decisió presa (2026-10-04):** la penalització de permanència es queda
acumulativa, sense finestra ni terra. És volguda: penalitzar les cançons
que porten molt de temps al top és el que manté la rotació. Conseqüència
assumida: el #1 el decideixen les penalitzacions i no l'audiència —el
28-09 Socunbohemio és #1 sent **tercer** per senyal, i Rosalía, que té
l'audiència més gran de CAT, puntua al 30 % després de 19 setmanes.

## Sprint 2026-09-26 — Instagram: qui havia acceptat i qui no vam anunciar

Dos forats al mateix lloc: convidàvem i no registràvem el resultat.

**Col·laboracions.** L'ADR-0015 §5.5 va tancar la via de l'API i va
deixar l'acceptació com un clic manual. Ningú no clicava: de les 9
acceptacions reals, 6 constaven `caducada` o `pendent`, i quatre
d'eixos artistes complien 90 dies de penalització per una col·laboració
que havien acceptat. L'API continua tancada (recomprovat a v19, v21 i
v23: `collaborators` no existeix ni com a camp ni com a aresta), però la
co-autoria és pública al capçal del post i `…/embed/captioned/` la
serveix renderitzada, sense sessió. `conciliar_colaboracions_ig` la
llig cada dia i **només confirma, mai descobreix**: creua el capçal amb
els usernames convidats en eixe media, i el peu de foto —on els artistes
ixen mencionats amb @ sempre— no compta. Primera setmana en producció:
Terra i Sal detectada sola el 30-09, un dia després de la invitació.

**Novetats.** La finestra corria sobre `data_llancament` amb el tall a
«publicació anterior + 1 dia». La música s'estrena els divendres,
`nous_singles` ix els divendres a les 10:00, i les estrenes del dia
entren al catàleg durant la vesprada: **41 de 136 llançaments entre
juliol i setembre no s'han anunciat mai** (30 %), entre ells Marta
Shanti «Flama» —que ens va avisar que l'estrenava— i Socunbohemio «Què
serà de mi?», que eixa setmana era el #1 de Catalunya. Ara la finestra
és el cursor d'ingesta, i `Album.anunciat_at` registra el fet en lloc
d'inferir-lo: el cursor diu quins llançaments toquen en *aquesta*
finestra, el segell diu si s'ha anunciat *mai*. La sonda «cançó del dia»
dona el torn a qui es va quedar sense anunci, per damunt de l'ordre per
escoltes: 48 cançons elegibles, unes sis setmanes reparant-ho.

**Pendent d'aquest fil:**
1. Vigilar la primera setmana de la prioritat de la sonda: que les
   sondes isquen de les 48 i no es repetisquen.
2. La migració 0105 replica la finestra antiga i per tant no encerta els
   dos posts que ja van eixir amb el cursor (29-09 i 02-10). Dos àlbums
   de frontera corregits a mà el 04-10; si es torna a tocar la finestra,
   recordar que el replay i el cursor no són la mateixa cosa.

## Ops 2026-09-28 — La verificació de Search Console s'havia perdut del DNS

Correus de `tq-health` dos matins seguits: `recollir_metrics_gsc` en FAIL
amb 403 `User does not have sufficient permission`. No era codi. El
registre `google-site-verification` de `topquaranta.cat` ja no estava a
la zona de cdmon —hi quedaven l'SPF, el DMARC i el BIMI i prou—, Google
va revalidar i va degradar `admin@topquaranta.cat` a `siteUnverifiedUser`.
El serial del SOA apuntava al 21/08 com a última modificació anterior:
cinc setmanes entre la pèrdua i l'avís.

Reparat afegint el TXT que demanava el diàleg de verificació del compte
correcte (cap dels dos tokens que teníem apuntats servia; n'emet un per
compte i propietat). Propietat verificada, el servidor torna a veure
`siteOwner`, i els dos dies caiguts recuperats amb
`recollir_metrics_gsc --date`: 117 files el 25/09 i 150 el 26/09.
`tq-health` torna a 🟢 amb 0 anomalies.

De passada, `CDMON_API_KEY` ja és al `.env` del servidor. El runbook §8
la documentava des de sempre però no existia enlloc — ni al servidor, ni
en local, ni en cap repo.

**Pendent d'aquest fil:**
1. Llevar del panell de cdmon el TXT de verificació sobrant que va
   quedar a l'arrel. No es pot fer per API: `dnsrecords/delete` ignora
   el `value` i esborra tot el `host`+`type`, o siga que s'enduria
   l'SPF (comprovat en un host de prova; veure `docs/LESSONS.md`).
2. Decidir si val la pena una comprovació del TXT de verificació a
   `tq-health`. Avui la detecció funciona però arriba quan el cron ja
   falla; una sonda al registre tancaria la finestra de cinc setmanes.

## Sprint 2026-09-18 — El model era bo; el que no arribava era la nota

El Miquel demanava netejar el ML perquè li donava cançons «confiadament
equivocades» al panell. Mesurat, el classificador no té res de roín:
validació agrupada per artista, fora de mostra sobre 19.905 decisions,
dona ROC-AUC 0,9994 amb les features d'avui, 0,9982 recalculant els
ratios causalment i 0,9922 llevant tota feature d'historial. Whisper tot
sol es queda a 0,9356.

El que fallava era el repartiment. El 15 % de les 1.013 pendents portava
una `ml_confianca` desada que ja no és la que el model dona, i el 7 %
una `ml_classe` distinta. Tres de les deu files de dalt de
`/staff/cancons` eren falses: «Everybody's changing (Acústic)» hi eixia
com A 0,98 quan el model la classifica C 0,27.

La causa era `recalcular_ml_si_cal()`, un fil dimoni dins del worker de
gunicorn disparat cada 5 decisions de l'staff: ~26 min de feina, marca
de temps escrita només al final (així que les còpies s'apilaven sense
lock) i mort silenciosa en cada reciclatge de worker. L'última execució
acabada va ser el 13/09; les 27 decisions dels quatre dies següents no
en van llançar cap. Ara és cron a les 05:45 amb `SingletonLock`, com la
resta del projecte.

**Pendent d'aquest fil**, per ordre:
1. Puntuar en escriure: una cançó es repuntua quan entra i quan li
   canvia l'estat de Whisper, MusicBrainz o Spotify.
2. `ml_scored_at` a `Canco`, i el número a `/staff/estat`, perquè
   l'obsolescència es veja.
3. Gate de reentrenament: tall temporal retingut, i si els trams A
   empitjoren no se substitueix el model viu. La ranura del rollback ja
   existeix (`ml_model.pre_whisper.joblib`).
4. Features causals a l'entrenament: les d'historial es calculen amb
   l'estat d'avui i no amb el del dia de la decisió. Val una mil·lèsima
   de ROC-AUC, així que va l'última.
5. ~~Brief diari de revisió: 11 cançons/dia, que és el que ja calcula
   `target_verificacio_setmanal` a `estat.py`~~ — fet el 2026-10-15 (vegeu
   el sprint d'eixe dia).

Descartat després de mesurar-ho: calibrar el bosc. Causalment el tram
A++ encerta el 99,6 %, o siga que la calibració no era el problema.

## Sprint 2026-09-01 — El correu de YouTube deixa de preguntar el que ja sap

YouTube compta al top des del 26/08 i els llindars ja estan on el Miquel
els ha volgut deixar, així que les preguntes de la fase de bootstrap
tenien resposta i el correu encara les feia cada matí. Fora: el factor
visualitzacions/escolta amb el seu històric de 5 dies, la separació per
carril, la dispersió per artista, «què guanyaríem» i el compte enrere de
l'activació. Queda el que continua viu: la taula del top (ara amb capçalera
«sense YT», i un avís en roig si `actiu` caiguera), les 10 recerques del
dia, cobertura, punt cec, senyal i incidències. De pas, el correu deixa de
duplicar el delta per vídeo: llig `ranking.senyal_youtube` com el rànquing
(el `_increments` local queda només per a Last.fm), i la versió de text pla
guanya el bloc del top que no tenia. Tests de la comparativa reescrits a
`test_informe_yt_top.py`; el que guardava el delta per vídeo ja vivia a
`ranking/tests/test_youtube_al_top.py`.

**Pendent d'aquest fil:** cap; quan la cua de recerques quede buida,
esborrar la línia del cron.

## Sprint 2026-08-22 bis — El senyal ha de dir de quina gravació parla

Un remix acabat de traure, «DIUMENGE SENSE DRAMA (Remix)» de Mon DJ, va
entrar al número 2 de PPCC amb dos dies de vida. No era seu: Last.fm no
coneix el remix, la cadena de recuperació d'`err=6` lleva «(Remix)»
igual que lleva «(Remaster)», va preguntar pel títol pelat a través del
col·laborador Els Catarres i es va quedar amb la pàgina de l'original.
705 escoltes, 273 oients, idèntiques a la nostra base de dades. La
detecció de drift no ho veu perquè normalitza els dos costats abans de
comparar.

**El que demanem i el que ens tornen han de portar els mateixos
marcadors de versió** (#457) — remix, directe, acústica, demo,
instrumental. No és una llista negra: cap títol es descarta per contenir
eixes paraules, és una condició de simetria. Un remaster o un «(feat.
X)» és la mateixa cinta i es continua recuperant pel títol pelat. Eren
~60 files al dia, sobretot directes: «El Boig de la Ciutat (En Directe
al Palau Sant Jordi)» portava les 25.033 escoltes de la versió d'estudi.
Les 1.150 files ja desades es deixen caducar soles (decisió del Miquel,
22/08): treure 108 cançons dels tops de colp es nota massa.

**L'Art Track data la gravació** (#458). El distribuïdor el genera el
dia del llançament, així que la seua data de publicació diu quan va
existir la música, mentre que la nostra pot ser la d'una reedició. Si és
més de 180 dies anterior, la cançó no entra per la branca de llançament
fresc —l'única que banca el playcount de tota la vida com si fóra una
setmana, i la que va posar el remix al 2 i el Bocc a l'1 al juliol— i
val 0 fins que el nostre senyal acumula base. Mostra de 500 cançons:
93,4 % dels Art Tracks dins de ±30 dies de la nostra data, cap entre 61
i 180, i el 2 % que passa de l'any són remàsters i reedicions; el
llindar va al mig del buit. Cobertura 73 % del catàleg viu, cost zero de
quota. Last.fm no serveix per a això: `track.getInfo` no dona cap data.

**Pendent d'aquest fil:** el camp s'omple sol amb el cron del 23/08 a
les 06:30. Si el 73 % de YouTube es queda curt, el graó següent és
`first-release-date` de MusicBrainz (cobreix el 15 %, corrobora els
casos mirats) i, com a senyal de rebuig, el nom de l'àlbum que Last.fm
anomena (fiable, però només ve en el 44 % de les respostes).

## Sprint 2026-08-22 — Feina que no es podia fer, i una cua sense fons

Tres coses que semblaven independents i totes eren la mateixa: demanar
feina que ningú pot fer.

**El correu de YouTube demanava el canal d'artistes pendents** (#453).
Una cançó pot ser verificada pel mèrit dels seus col·laboradors mentre
l'artista principal continua a la cua de pendents —«Hores Extres» de
Sr. À—, i els tres calaixos d'artista del correu no filtraven `aprovat`.
L'enllaç anava a `/staff/artistes/sense-youtube`, que filtra `aprovat=1`:
l'artista no hi apareixia i la fila tornava cada matí. Ara passen per
`Artista.objects.public()`; la cançó continua a la llista, que aparellar
un vídeo sí que és feina d'avui. 225 → 205 artistes pendents de canal.

**El cron de MusicBrainz repassava els 14.731 descartats** (#454). El
STUCK diari no era ni MB ni la xarxa (comprovat amb curl i amb el nostre
client des d'un procés nou mentre el cron fallava: 80-200 ms): la cua
incloïa els artistes rebutjats, que només es guarden per integritat
d'FK. El 22/08 el catàleg viu estava fresc —0 aprovats, 25 pendents— i
el cron passava l'hora sencera repassant rebutjats, s'allargava més
enllà de l'hora i el següent saltava pel lock. Un `.exclude()`: el run
va passar de 75-90 min a **90 segons**, «Cua buida — tot fresc».

**1,3 GB de syslog d'un sol avís** (#455). 94.921 còpies d'un
`UserWarning` de sklearn escopides pel reentrenament de fons del ML;
sense comprimir una setmana perquè rsyslog rota `weekly` amb
`delaycompress`. Filtre als settings base. De pas, neteja de la caixa
—syslog vell, binaris del CLI supersedits, el stalwart retirat (excepte
la config i la clau), cache d'apt i revisions de snap deshabilitades—:
**81 % → 70 %**, d'11 G lliures.

**Pendent d'aquest fil:** ~1,2 G més de `/root/.vscode-server` quan es
tanquen les dues sessions vives que encara el fan servir; i confirmar al
syslog d'ací a uns dies que l'avís de sklearn ha callat de veres.

## Sprint 2026-08-19 bis — El correu de YouTube reparteix feina

El descobriment automàtic ja ha passat per tot el catàleg (98 % dels
artistes, 0 per provar): el que queda del buit —536 cançons sense cap
vídeo i 155 del punt cec— només el tanca una persona. El correu diari
passa de ser un panell d'estat a repartir **10 recerques al dia** amb la
cerca escrita i l'enllaç al lloc on desar la resposta; ordre: artista
sense cap canal → cançó cega → canal propi d'un artista que ja surt al
top. Perquè hi haja on desar-ho, la fitxa de cançó accepta un vídeo
enganxat (Art Track si no en té, carril extra si ja en té) i un tercer
estat `youtube_revisat` («mirat, no en té») que és el que fa que la cua
es buide en lloc de repetir-se. Correcció al pas: «connectada» ara vol
dir Art Track **o** carril propi, la mateixa regla que fa servir el
mesurador — abans la cobertura era pessimista i la llista demanava
cançons que ja es mesuraven. El correu també separa les files noves per
causa (per YT / pel terra / per ordre) i diu la data d'activació
(26/08) i el primer top oficial que la portarà (29/08) en lloc d'un
compte enrere.

**Pendent d'aquest fil:** decidir amb el provisional del 26/08 a la mà
si cal tocar res; i, si es vol anar a per les 155 del punt cec sense
vídeo, mesurar quantes es resolen de veres a mà abans d'invertir-hi
més matins.

## Sprint 2026-08-19 — Docs: només el que importa

Postura del Miquel: la documentació només diu el que és important; un
canvi toca un doc només si canvia una invariant; l'override de la porta
és el cas normal (75–90 % sa). Executat en 3 PRs (#446, #447, #448):
`docs/architecture/` 24 → 8 docs d'invariants (6.416 → ~800 línies, cada
invariant amb el test que la guarda); ADRs → `DECISIONS.md` (138) i
post-mortems → `LESSONS.md` (129, 40 incidents amb guarda verificada);
runbook fusionat amb infra/EMAIL/ssh-keys/retention/deprecation/
backup-offsite/identities (1.013 → 336, 10 contradiccions resoltes cap
al codi); CLAUDE.md 530 → 209; 65 notes de sessió de l'arrel + audits +
recon + roadmap narratiu + tot el que s'ha absorbit → `docs/archive/`
(140 fitxers, 26.400 línies, fora del mapa i del link-checker).
**Docs vius: 84 fitxers / 17.100 línies (+65 notes / 10.000 a l'arrel)
→ 25 fitxers / 3.100 línies.** Portes iguals (400 dur, sense
grandfathered; mapa 42 → 12 entrades). Política a
`conventions.md` §Documentation.

> Sprints completats i narrats: `docs/archive/sprints/roadmap-sprints-2026-05-to-2026-08.md`.

## Estat actual

- **Públic**: `https://www.topquaranta.cat/` — React SPA a l'arrel.
  Pàgines redissenyades amb llenguatge editorial (bandes alternants
  ink/blanc + Playfair) als sprints H/I bis/J bis: `/`, `/top`,
  `/artistes`, `/mapa`, `/comunitat`, `/com-funciona`. Tot WCAG AA
  (axe-core 0 violacions a 10 URLs auditades).
- **Staff**: `/staff/*` — 17 pàgines React + DRF. Taules amb scroll
  horitzontal a mòbil (Sprint J ter). Filter-panel pattern reutilitzat
  per la pàgina pública d'artistes.
- **Auth**: sessions Django + CSRF + TOTP 2FA per staff.
- **Pipeline**: nightly chain documentada a `docs/architecture/ingesta.md`.
- **DB**: PostgreSQL 14, 48 taules (nova `Album.last_album_check`).
  Volums actuals (2026-05-03): ~1.9k artistes aprovats, ~2.5k cançons
  verificades, 5 territoris amb top oficial actiu.
- **ML**: 79 features, ROC-AUC 0.9994 (post Whisper + MB).
- **Infra**: Caddy + gunicorn :8083 amb `ExecReload=HUP`.
- **Distribució**: 6 canals actius o configurables — Instagram,
  Mastodon, Bluesky (carrusel 4 imatges), Telegram (media-group),
  newsletter, RSS. Esborrat remot real per a tots des de
  `/staff/social`. Renders en JPG q90 (Step 3a). Story set PPCC
  reescrit a 7 slides editorials (intro → top 40-11 → top 10-4 →
  podi → #1 hero amb clímax Playfair → novetats → outro groc),
  ordenats cap al clímax del #1 (Step 3b, 2026-06-01) i amb el
  redisseny visual validat portat al renderer Pillow — noves
  famílies OFL Anton / Bricolage Grotesque / Instrument Serif /
  Playfair 800 a `social/fonts/` (redisseny Step 3b, 2026-06-02).
  Stories territorials (CAT/VAL/BAL) portades a la mateixa estructura
  editorial (Step 3c, 2026-06-04). Detall a
  `docs/architecture/social.md`.
- **Analytics**: suite ètica completa (K1-K4 + GoAccess) a
  `/staff/analytics`. Pageviews, UTM, KPIs de pipeline, mètriques
  socials per post i per compte, GoAccess sobre logs Caddy darrere
  auth staff. Email digest setmanal als admins. Cap PII; cap
  third-party JS. Detall a `docs/architecture/analytics.md`.
- **Stack**: Python 3.12 + Django 6.0 + scikit-learn 1.8 (bumped
  2026-05-04 amb venv-swap calent, sense downtime). Vite 8.0.11 +
  postcss 8.5.14 (Dependabot 2026-05-07, 0 vulnerabilitats obertes).
- **CI**: 5 jobs a `.github/workflows/ci.yml` — `tests` (pytest, 269+),
  `lint` (black + isort), `frontend-tests` (vitest, 14), `migrations`
  (makemigrations --check), `destructive-migrations` (soft warning a
  PRs amb `RemoveField`/`DeleteModel`/`RenameField`/`RenameModel`).

Si vols més detall del que es va lliurar a cada sprint, vés a la
secció [Sprints — completats](#sprints--completats) més avall.

---

## Phase status

Cada **fase** és una era del projecte (estructural). Cada **sprint**
dins una fase és un lliurament concret. Les fases ja són totes ✅;
l'activitat des d'abril 2026 viu en sprints.

| Fase | Resum | Estat |
|---|---|---|
| 0 | Esquelet del projecte, settings split | ✅ |
| 1 | Importació legacy (taules buidades a Phase 8) | ✅ |
| 2 | Ingesta Last.fm | ✅ |
| 3 | Normalització Formula B (Phase 4 la va deprecar) | ✅ |
| 4 | Algorisme de top portat a Python (v1) | ✅ |
| 5 | Top provisional + revisió staff | ✅ |
| 6 | Pipeline metadata Deezer + lloc públic | ✅ |
| 7 | Panell `/staff/` propi | ✅ |
| 8 | Neteja legacy (taules, codi, serveis) | ✅ 2026-04-16 |
| Audit | Consolidació + reescriptura docs | ✅ 2026-04-16 |
| Ops | `tq-health` + backups diaris + settings | ✅ 2026-04-16 |
| 9 | **Excellence** — security + reliability + arch + culture | ✅ (history a `docs/history/roadmap.md` (sprints A–J ter)) |
| 10 | Migració React SPA + neteja Django UI | ✅ 2026-04-21 |
| 11 | Plataforma comunitat (Grup C) | ✅ 2026-04-21 |
| 12 | Sprints temàtics A–J ter (vegeu sota) | ✅ |

---

## Sprints — pendents

Per ordre de prioritat (no alfabètic). Quan se'n fa un, es mou a la
secció _completats_ amb la data i el detall.

### 1. Sprint — Distribució v2 (refinaments + estadístiques)

> Iteració sobre la infraestructura multi-canal del Sprint I bis.
> El renderer i els clients ja són sòlids; ara toca **mesurar què
> arriba al públic**, **netejar la cua de pendents col·labs** que
> el `_upsert_track` crea de manera massa generosa, i pulir
> detalls de format que han anat sortint en l'ús real.

> **Estadístiques per canal**: tot mogut a la suite analytics
> (Sprint K, completat 2026-05-04). `MetricaSocialPost` per
> publicació + dia, `MetricaSocialPlatform` per gauge de compte.
> Telegram per-post no és viable via Bot API (limitació del
> protocol, documentada). Newsletter/Brevo open-rate queda com a
> backlog menor. Vegeu `docs/architecture/analytics.md`.

**Neteja de pendents col·labs brossa** (caçat 2026-05-03):
- [x] Comand `netejar_pendents_no_ppcc` (lliurat 2026-05-06):
      descarta `font_descoberta in (collaborador, deezer_contributor)`
      + `aprovat=False, pendent_review=True` + sense cançons
      principals + sense localitats PPCC + sense `StaffAuditLog`
      target. Cap 500/run; cron Mon 02:15. Acció: `pendent_review=False`
      (descartat) + audit `pendent_descartar` amb `motiu=auto_no_ppcc`.
      Backlog inicial detectat: ~1830; drena en 4 setmanes.
- [x] **Diferir creació de col·laboradors fins a verificació**
      (lliurat 2026-05-07, commit `bfa594a`). En lloc d'una heurística
      sobre profile mixt, atac directe al símptoma: cap pendent
      `Artista` es crea durant la ingesta. Tots els contributors
      desconeguts (que no es troben per `ArtistaDeezer.deezer_id`)
      s'aparquen a `Canco.contributors_raw` (JSONField). Quan staff
      o ML auto-ML aproven la cançó, `processar_collaboradors_pendents`
      els materialitza com a `Artista(pendent_review=True)`. Cançons
      rebutjades mai arriben aquí — elimina ~76 % del soroll de la
      cua (és la quota d'`album_incorrecte` als rebuigs).

**Refinaments del renderer** (post-feedback usuari):
- [x] **Slides de novetats** (lliurat 2026-05-06): aplicada
      readability v3 a `_feed_album_slide` (artist 36 → 44, títol-
      cover gutter de 50 px → 20 px) i `_feed_singles_slide`
      (f_song 28 → 40, top padding y+12 → y+0). Mateixes
      proporcions de cover/icon/row_h que el feed_list_slide.
- [x] **Stories CTA** (`_story_cta`) bumpada 56 → 64 (shipped
      2026-05-07, commit `2b5ca0d`).
- [x] **Portada novetats**: +54 px marge esquerre ja aplicat a
      `_feed_novetats_portada` (verificat 2026-05-07, commit `2b5ca0d`).
- [ ] Mode dark/light per al story footer: ara mateix
      «topquaranta.cat» va sempre en `COLOR_TEXT_MUTED`. Verificar
      contrast sobre territoris de color clar (amber/yellow) si
      mai posem una targeta clara.

**Refinaments operatius**:
- [ ] Carrousel BS/Mastodon: actualment passa portada + 3 list
      slides. Si el top és del tipus `novetats` (singles/albums),
      el slide 0 és la portada de novetats (no llista) — s'haurien
      de tractar diferent? Decidir entre:
      (a) novetats també envien 4 imatges (portada + 3 album/single
          slides); o
      (b) novetats només envien la portada (singletons).
- [x] **Plantilla d'alt-text rica** (shipped 2026-05-07, commit
      `2b5ca0d`): alt-text per slide amb context i posicions
      explícites, alineat amb a11y guidelines.
- [x] **Programació flexible** (lot B, shipped 2026-05-07, commit
      `3df1b6a`): delay per canal configurable a
      `ConfiguracioGlobal`.
- [x] **Re-publicar amb correcció** (lot C, shipped 2026-05-07,
      commit `3df1b6a`): botó al panell social que esborra el
      post remot + regenera + republica en un sol pas.

**A11y + i18n**:
- [x] Text alternatiu al carrusel IG (shipped 2026-05-07, commit
      `2b5ca0d`): alt-text propagat via `upload_carousel_item` ara
      també a Instagram, alineat amb Mastodon i Bluesky.
- [ ] Verificar contrast de tots els colors de territori sobre
      les pastilles del slide list (alguna fila tinta vs
      `COLOR_TEXT_MUTED` pot quedar baix-contrast).

### 2. Sprint S — SEO Bloc D (CWV + off-page outreach)

> Estratègia documentada el 2026-05-06 a `docs/architecture/web.md`.
> Blocs A+B+C executats el mateix dia. **GSC ja verificat + PSI cron
> actiu + `/genere/<slug>` lliurats després** (auditoria 2026-05-07);
> el que queda és Core Web Vitals + outreach manual.

**Decisions de l'sprint** (preses 2026-05-06):
- Templates SSR-bot estil **full alternative HTML** (no només meta) —
  utilitzable per usuaris amb JS desactivat (a11y win) a banda de
  servir per als crawlers.
- **OG image dinàmica** generada per Django per cada entitat (similar
  al renderer social), no estàtic.
- **Bot UA list inclou bots d'IA** (GPTBot, ClaudeBot, PerplexityBot,
  Bytespider) — apareixem al training data, és free reach.
- **`updated_at` com a `auto_now=True`** + backfill intel·ligent per
  model (Artista: mb_last_sync, Album: last_album_check, Canco:
  created_at).
- **304 Not Modified** quan l'entitat no ha canviat — estalvi de
  bandwidth + premia el crawl budget.
- **`hreflang="ca"`** als links alternates encara que només tenim
  un idioma (assenyala explícitament Catalan a Google internacional).
- **Política d'indexació**: només `verificada=True, activa=True` per
  cançons; `aprovat=True` per artistes; albums = aprovat OR té cançons
  verificades. **Quan staff desverifica una entitat, el SSR retorna
  404** (Google la treu del SERP en hores).

**Lliurat post-Bloc-C**:
- [x] **GSC monitoring**: domini verificat, dades arribant.
- [x] **PageSpeed Insights API**: cron `recollir_metrics_psi` 21:30.
- [x] **`/genere/<slug>`**: vista a `web/seo/views.py:652` amb
      `Artista.genere_canonical` data-driven.

**Bloc D pendent**:
- [ ] **Core Web Vitals**: parcialment fet (shipped 2026-05-07,
      commit `f29d06b`): JS chunk splitting (manualChunks per
      recharts) + preconnect + critical CSS inline. Pendent: WebP +
      LCP/INP/CLS verds confirmats al PageSpeed Insights.
- [ ] **Wikidata enrichment**: afegir `P5826` (TopQuaranta artist ID)
      property a Wikidata (procés manual via tutorial wikidata.org).
- [ ] **MusicBrainz outreach**: afegir el nostre URL com a `urls` a
      cada artiste de MB (procés manual o cron amb credencials MB).
- [ ] **Press kit page** (`/premsa`): logos, dossier PDF, contacte —
      atrau backlinks naturals.
- [ ] **Embed widget**: codi JS embedable (`<iframe>` o
      `<div data-tq-top="...">` + script.js) perquè blogs/festivals
      mostrin un mini-top a la seva web. Cada embed és un backlink.

### 4. Backlog menor

Items petits per fer en sessions curtes:

- [ ] **Upgrade PostgreSQL 14 → 16** (`pg_upgradecluster` a Ubuntu
      22.04). Django 6.1+ exigeix PG 15 i està blocat a
      `dependabot.yml` (incident 2026-08-31, `docs/LESSONS.md`);
      en acabar l'upgrade, retirar l'`ignore` de dependabot.
- [x] ~~**Reautoritzar el token d'Instagram**~~ — fet 2026-09-09: el cron
      de l'1/09 ja l'havia refrescat però només l'imprimia al log; aplicat
      a mà (caduca 2026-10-31) i #487 fa que el cron desi la fila.

- ~~**Backups off-site**~~ — risc acceptat (decisió 2026-05-07,
      documentada a `docs/ops/runbook.md` §4). Reconsiderar només si
      l'audiència creix més enllà de hobbyist scale o la curació
      esdevé legalment rellevant.
- [ ] Snapshot baseline del model RF abans del proper retrain (`cp
      ml_model.joblib ml_model.baseline-YYYY-MM-DD.joblib`) per A/B
      sobre el set de 48 clips si el nou retrain regredeix.
- [ ] Test coverage 52% → 70%. Gaps coneguts: `music/services.py`,
      `music/verificacio.py`, `ranking/senyal.py`. Sessions curtes a
      estones lliures. (`obtenir_senyal` ja a 87 % — 2026-05-06.)
- [ ] **Centralitzar hardcodes** (auditoria 2026-05-06): part feta —
      `social/colors.py` i `social/constants.py` existeixen
      (`HTTP_TIMEOUT_S=60` ja consolidat). Pendent:
      `settings.API_PAGINATION` (~5 endpoints amb `page_size=N`
      hardcodejats), `settings.SITE_URLS` (URLs socials + newsletter),
      i auditoria final dels callsites residuals (~1 hex color encara
      al wild a `social/`).
- [x] `ArtistaQuerySet` managers (lliurat 2026-05-07):
      `.public()`, `.pendents()`, `.with_ppcc()`, `.with_mbid()`.
      13 callsites migrats. 6 tests unitaris.
- [x] **`web/api/serializers.py`** (lliurat 2026-05-06, commit `3f7bd86`):
      shared serializers + migració d'album/canco/top/home. Pendent
      ampliar a la resta d'endpoints quan toque.
- [x] **`useApi` hook** (lliurat 2026-05-06): a `web-react/src/hooks/useApi.js`.
      HomePage subcomponents, ArtistesPage, MapaPage, ComunitatPage,
      ComunitatPublicaPage, ComunitatPublicarPage, MissatgesPage,
      SolicitarGestio search ja migrats. Resta SPA pendent per migrar
      gradualment.
- [ ] **`BaseSignalCommand`** (auditoria 2026-05-06): per a `--dry-run`
      + `--limit` + `SingletonLock` (~12 commands). Encara no creat;
      `music/management_helpers.py` (commit `d8d3643`) ha extret
      l'argparse boilerplate compartit, però la classe-base com a tal
      queda pendent.
- [x] **Algorithm robustness — extrapolation gate** (lliurat 2026-05-07,
      commit `253faf2`): drop "lifetime extrapolation"; `algorisme.py`
      ara només compta senyal observat real.
- [x] **`corregit=True` exclòs del ranking** (lliurat 2026-05-07):
      `algorisme.py` ara filtra `error=False, corregit=False` al
      pull de senyal. Defensa contra contaminació a l'err=6 retry
      path quan `_detect_drift` flag-eja un artiste mismatched.
- [ ] **Alias double-count guard URL-based** (auditoria 2026-05-06):
      `_normalize_lastfm_url` ja existeix a `detectar_lastfm_aliases.py:56`
      però `get_track_info_literal:258` encara fa case-fold check propi.
      Pendent: importar i reutilitzar la versió URL-based (més robust).
- [x] **`StaffAuditLog.ACTION_CHOICES`** (lliurat 2026-05-07): afegit
      `artista_sync_mb`, `pendent_orphan_merged`, `feedback_resolt`,
      `usuari_esborrar`, `usuari_reenviar_verificacio`,
      `usuari_enviar_reset_password`, `<channel>_publicat` × 4.
      Migració 0067.
- [ ] **CSP `unsafe-inline`** (Caddyfile): migrar a nonce-based al
      build de Vite. Sprint dedicat de seguretat.
- [x] **Codi mort** (lliurat 2026-05-07): esborrats 9 fitxers
      buits/placeholders: `ingesta/pipeline.py`, `music/views.py`,
      `music/tests.py`, `ingesta/views.py`, `ingesta/models.py`,
      `ingesta/tests.py`, `social/views.py`, `social/admin.py`,
      `ranking/tests.py`. **`Album.cancons_obtingudes`** purgat per
      migració `0069_remove_album_cancons_obtingudes`. Pendent:
      `backfill_album_source.py` (cal verificar cua buida abans).
- [ ] **Watchdog silent-noop → tq-health** (auditoria 2026-05-06):
      `tq-run` retorna `status=OK` quan exit-code=0. El protocol
      WORK_DONE ja existeix (commit `c3d0f7d`) i les comandes el
      poden emetre, però `tq-health` encara no flag-eja "0 units of
      work" en runs consecutius. Pendent: connectar el protocol a
      `tq-health`.
- [x] **Secret rotation runbook** (lliurat — secció §9 a
      `docs/ops/runbook.md`).
- [ ] **Brevo open/click rate** per als emails de newsletter.
      Sprint K (analytics) va deixar les bases per a `MetricaSocial*`;
      Brevo exposa `/v3/smtp/statistics/aggregatedReport` amb
      `tags=newsletter-YYYY-wWW` si etiquetem cada enviament. Un cop
      fet, el dashboard `/staff/analytics` afegeix open-rate per
      setmana.
- [ ] **Botons de compartir** a `CancoPage`/`AlbumPage`/`ArtistaPage`
      (Web Share API + fallbacks copy-to-clipboard / Mastodon /
      Bluesky / Telegram). Amb l'allowlist `share_click` ja
      preparada al backend, només cal cridar
      `trackEvent('share_click', surface, network)` als handlers.
- [ ] **Reproductor de previews** (Deezer 30 s) als detall de
      cançó. Si s'afegeix, l'event `play_preview` ja és a
      l'allowlist.
- [ ] Valorar correu @topquaranta.cat: avui Sprint G va concloure
      "stay on cdmon"; revisitar si el volum d'enviaments puja.
- [x] ~~**Stalwart polish**~~ — sense objecte des del 2026-08-18: Stalwart s'ha retirat i les bústies han passat a Purelymail. Vegeu `docs/ops/runbook.md (mail)`.
- [ ] **Gmail avatar** per `info@`/`admin@` quan se reseti el límit
      del telèfon (ara només `miquel@` té Google Account associat).
- [ ] (Quan Hetzner ens desbloca port 25 outbound) considerar treure
      els relays Brevo/Resend i fer entrega directa des de Stalwart.
      Implica warm-up d'IP de 4-8 setmanes + maintenance més pesat.

> **Sprint K — Capa editorial pública**: descartat. La intenció
> original (donar entrada clara a un visitant nou) la va cobrir
> Sprint H + `/com-funciona` + el redisseny editorial dels Sprints
> I bis i J bis.

---

### 5. Backlog: deute tècnic detectat 2026-05-11

Auditoria d'higiene del 2026-05-11. Baixa prioritat; un sol PR per
ítem o agrupats per àrea quan se'n decideixi atacar.

- [ ] **Frontend palette literals** (auditoria C2.3): hex codes
      hardcoded en lloc de `var(--color-tq-*)` a
      `StaffAnalyticsPage.jsx`, `MapaPage.jsx`,
      `TopBreakdownPanel.jsx`, `FilterPanel.jsx`, `Alert.jsx`,
      `CancoPage.jsx::TERRITORI_COLORS`. Recharts no admet `var()`
      directament; cal un `palette.js` central que exporti els
      tokens com a JS strings.
- [ ] **Business-policy `timedelta(days=…)` windows** (auditoria
      C1.1): 11+ punts amb significat semàntic (cooldowns album,
      finestres novetat/senyal/sitemap) escampats per
      `obtenir_novetats.py`, `algorisme.py`, `calcular_top.py`,
      `canco_views.py`, `sitemaps.py`. Centralitzar com
      `ALBUM_RECHECK_*`, `SENYAL_WINDOW_DAYS`, `NOVETAT_DAYS` a
      `music/constants.py`.
- [ ] **MusicBrainz rate constants** (auditoria C1.3):
      `RATE_LIMIT_SLEEP = 1.05` i `MAX_RETRIES = 3` viuen a
      `ingesta/clients/musicbrainz.py:27-28`; Deezer i Last.fm ja
      consumeixen les constants compartides. Afegir
      `MUSICBRAINZ_RATE_LIMIT` a `music/constants.py`.
- [ ] **Mòduls >900 LOC candidats a split** (auditoria C3):
      `music/models.py` (1311), `social/renderer.py` (1122),
      `web/api/staff/artistes.py` (961), `web/api/staff/estat.py`
      (920), `ingesta/management/commands/obtenir_novetats.py`
      (601). Cap és urgent; el split és ergonòmic, no funcional.

---

### 6. Backlog: deute tècnic detectat 2026-05-15

- [ ] **Sweep d'exception swallowing als management commands**:
      revisar tots els commands a `*/management/commands/*.py` per
      a patrons `try/except + return` que swallowen errors. Casos
      detectats fins ara: `tq-restore-test` (PR #17, fixat),
      `recollir_metrics_gsc` (PR següent, fixat). Hipòtesi: hi ha
      més. `tq-health` no els detecta perquè `tq-run` veu exit 0.
      Fer: `grep -rn "except Exception" --include="*.py"
      management/commands/` i revisar cada match per veure si el
      bloc fa `return` (swallow) o `raise` (propaga).

---

