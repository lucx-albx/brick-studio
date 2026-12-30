# Riferimento permanente — braccio classico v004

## Fonti
- LDraw Parts Library, braccio destro 3818 / 982: https://library.ldraw.org/parts/7182 (cercare 3818.dat se il link cambia).
- LDraw Parts Library, braccio sinistro 3819 / 981: https://library.ldraw.org/parts/7186
- Archivio storico delle coordinate di 3818.dat: https://sources.debian.org/src/ldraw-parts/1601%2Bds-1/parts/3818.dat/
- Specifiche unità e assi LDraw: https://www.ldraw.org/article/218.html
- Fotografie dei componenti fisici: https://www.bricklink.com/v2/catalog/catalogitem.page?P=982 e https://www.bricklink.com/v2/catalog/catalogitem.page?P=981

Riferimenti consultati per capire forma, orientamento e ordine di grandezza; LDraw è una libreria comunitaria, non CAD industriale certificato da LEGO. Parti di riferimento attribuite a Chris Dee, licenza CC BY 4.0 nell'edizione corrente; archivio storico con licenza propria. Nessuna mesh, texture o codice LDraw inclusi o importati: il generatore costruisce un profilo matematico originale adattato allo standard di questa serie.

## Interpretazione geometrica
Nell'orientamento di riferimento LDraw del braccio, la differenza di direzione tra tratto superiore e inferiore è approssimativamente 45°. Il riferimento della cuffia inferiore nel file storico è circa Y=18.9, Z=-9.9 LDU, rispetto al centro gomito stimato Y=9, Z=0. LDU ≈ 0.4 mm; gli assi del formato non sono quelli di Blender. Questi numeri non devono essere copiati direttamente nei pivot del progetto.

In posa neutra della serie: spalla compatta, upper arm leggermente indietro e verso l'esterno, un solo gomito arrotondato, forearm in avanti e leggermente verso l'esterno. In vista laterale il cambio tra i due assi è circa 45°, NON un angolo di 90° né una curva S. La boccola segue la direzione inclinata dell'avambraccio, senza piega supplementare per ottenere un polso verticale. L'orientamento del clamp segue la boccola. Una mano perfettamente verticale non è un vincolo della posa neutra.

## Implementazione normativa
Le sole quote da usare sono Standards/geometry.json. Generatore: Tools/build_starter.py, funzione arm_v004_socket() e allineamento mano in assemble(). Parti: char_arm_l_v004 / char_arm_r_v004. Mantieni i pivot spalla e polso; specchia X per destra. Usa la stessa geometria per adulto e bambino. Le revisioni 1–3 delle braccia sono obsolete per nuovi personaggi. Non importare modelli esterni e non ridisegnare il profilo con primitive o spline arbitrarie. Verifica le misure effettive e le viste ortografiche, non soltanto i metadati.
