# Contratto degli asset — BrickStudio v1

Leggere `geometry.json` prima di creare o modificare una parte. È l'unica fonte numerica del progetto; non inventare valori alternativi da singole immagini. Tutte le quote sono mm; 1 mm = 0.001 Blender unit (scene Units: Metric, scale 1, mm). +Z su, -Y avanti, +X sinistra anatomica. Non scalare l'intero personaggio per ottenere un bambino.

## Ambito delle figure
Il default di una richiesta generica singolare è un adulto; se è specificato bambino, uno child. Più figure, mix adulto/child o scena comparativa esclusivamente su richiesta esplicita. Il controllo quote non richiede generare un altro personaggio. Correzioni mantengono quantità dei bersagli in input. Non cancellare figure preesistenti non bersaglio.

## Riferimento e dimensioni
La tavola in References è una guida visiva AI, non un disegno ingegneristico: privilegiare silhouette, rapporti e coerenza tra i modelli; non copiare meccanicamente le quote stampate. Le quote sono uno standard interno ripetibile, modificabile solo con migrazione esplicita di tutti gli asset e test. Nessun marchio inciso richiesto. Costruire asset originali per la serie.

## Contratto di ogni parte
- Una collection identificabile, una parte rigida per articolazione. Eventuali mesh secondarie (stampa, stemma, accessorio) appartengono alla parte e seguono il suo movimento. Nessun pezzo saldato alle parti mobili adiacenti.
- File fonte .blend modificabile, unit scale coerente. Rotazione neutra 0 salvo orientamento mano assemblata definito nel JSON, scale (1,1,1); vertici modellati in coordinate reali, non ridimensionamento a occhio.
- Origin nella posizione dell'attacco definito qui. La mesh è costruita attorno al pivot locale; non usare center of mass per riposizionarlo.
- ID immutabile es. char_head_classic_v001; nome collection ASSET__<id>; nome mesh <id>__<ruolo>. Stato draft/validated/approved/deprecated; versionamento v001, v002. Mai sovrascrivere una versione approved.
- Asset library: Append Collection da .blend; Link/override ammessi se serve aggiornamento comune. Non spostare i master; modificare copia di lavoro. Riusa la mesh originale; cambio materiale o stampa su copia/istanza, senza modificare la forma.
- Materiali ABS condivisi: non creare 30 materiali duplicati per lo stesso colore. UV coerenti, stampe piatte a contatto; texture alpha o decal aderente, mai occhi e bocca estrusi.

## Attacchi in posa neutra
Tutti gli offset sono in assi locali non ruotati e in mm, derivati dal JSON.
| Parte | Origin/pivot | Parent | Offset nel parent |
|---|---|---|---|
| ROOT | suolo, centro | scena | 0,0,0 |
| hips | centro cintura, base | ROOT | (0,0,axle_height + axle_to_belt_bottom) |
| torso | centro base | hips | (0,0,hips.height) |
| head | centro base corpo testa (sopra colletto) | torso | (0,0,torso.height + head.collar_height) |
| arm.L/R | centro spalla | torso | (±shoulder_x,0,shoulder_z) |
| hand.L/R | centro polso | arm.L/R | (±4.0,-0.65,-9.6) |
| leg.L/R | centro asse dell'anca | hips | (±leg_x,0,-axle_to_belt_bottom) |

Offset mano dal JSON; specchiare solo X per destra. In assemblaggio orientare +Z locale della mano lungo stem_axis_left (specchiato in X a destra); il generatore calcola la quaternion. Piede inferiore = Z locale -axle_height; piedi al suolo in posa iniziale. Testa, busto, braccia, mani, hips identici per adulto e bambino. Le gambe child sono varianti accorciate progettate attorno allo stesso punto di attacco. Il bacino e tutto il corpo sopra si spostano di 4.4 mm, non scalano.

## Braccio e polso — profilo revisione 4 obbligatoria
Invariati origin spalla, posizione pivot polso e handedness. Usa arm_v004_socket() e geometry.json: spalla compatta raccordata, upper arm moderatamente inclinato indietro e verso l’esterno, unico gomito raccordato, avambraccio inclinato in avanti. In vista laterale piega delle tangenti circa 45° (34–54°), upper 15–33°, lower 13–30°; centro gomito Y max 0.85–1.75 mm e |X| almeno 2.35 mm. L’asse dell’avambraccio termina nella boccola inclinata, senza ulteriore piega per portare il bordo in orizzontale. Leggi ARM_REFERENCE.md. Niente v001/v002/v003 nei nuovi personaggi.
- Boccola cieca coassiale allo stelo +Z locale del polso; asse neutro sinistro = stem_axis_left normalizzato, specchia X per destra. Il bordo inferiore è un piano perpendicolare a questo asse, 0.80 mm sopra il pivot lungo tale asse, raggio esterno 1.55, interno 1.20. Fondo interno a 1.85 mm lungo asse; stelo raggio 1.10, top 1.62. Usa rotazione neutra calcolata dal generatore.
- Clamp giallo: top +0.60 mm lungo l’asse locale del polso; gap target 0.20 mm, minimo 0.10 mm in neutro misurato lungo lo stesso asse. Nessuna faccia rossa oltre il piano cuff verso il clamp; nessuna compenetrazione sleeve/clamp o sleeve/stem. Solo lo stelo occupa il volume vuoto del socket.
- Il bordo resta regolare in close-up. Non traslare il pivot mano o cambiare le quote del braccio. L’orientamento neutro della mano deve invece seguire l’asse della boccola. Le parti restano distinte e ruotabili.
- QA: immagini front/side/3-4 e closeup; misura gap in mm, test di intersezione BVH e sola rotazione polso su copia se animazione richiesta.

## Mano — revisione 2 obbligatoria
Usa char_hand_c_grip_v002 e HAND_REFERENCE.md. La sola presa C ha profondità 4.0 mm lungo Y locale del polso, centro -0.20 mm, tolleranza 0.10 mm. Diametri 4.8/2.8 mm, apertura 100°, centro Z -1.8 mm, bevel 0.16 e stelo invariati. Non modificare la geometria arm v004, il pivot o la quaternion neutra. Non confondere la profondità assiale della presa con lo spessore radiale della parete. Misurare mesh valutata e controllare gap e intersezioni.

## Articolazioni
- Testa ruota attorno a Z; braccia e gambe principalmente attorno a X locale; mani ruotano intorno all'asse dello stelo/polso (nel rig finale orientare asse secondo neutro); nessun ginocchio/gomito deformabile se non richiesto.
- Parti rigidamente parentate oppure peso 1.0 su un singolo osso. Le stampe seguono esattamente il loro supporto.
- Cerniere e steli possono sovrapporsi internamente intenzionalmente. Non pretendere zero collisioni tra parti collegate; controllare invece silhouette, gap e intersezioni visibili in posa neutra e in movimento.
- Limiti angolari iniziali da validare visivamente, non promettere rotazioni a 360° se la geometria ostacola.
- Godot futuro: 1 unità = 1 metro (o scala di scena dichiarata per stile), asset GLB + test import; non modificare l'unità dell'asset master per il gioco.

## Mattoncini
X/Y allineati alla griglia 8 mm. Larghezza esterna = numero stud * pitch - planar_clearance. Altezza del corpo 9.6 mm (brick) o 3.2 (plate), stud sopra. Posizionare i successivi livelli usando altezza corpo, non altezza complessiva incl. stud. Stud diametro 4.8 mm. Pivot centro inferiore. Fondo cavo quando visibile, elementi interni solo se utili; niente incastri fisicamente simulati senza richiesta. Accessori sulla stessa griglia con socket espliciti.

## Confine libreria/personaggi
Applica Standards/WORKFLOW.md. Il catalogo è esclusivamente tecnico; personaggi completi sono file autonomi non registrati. Append parti locali, non Link a file sorgente; copia dati/materiali per personalizzazioni.
