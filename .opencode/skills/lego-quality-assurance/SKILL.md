---
name: lego-quality-assurance
description: Verifica asset e scene Blender con misure, normali, proporzioni, pivot, simmetria, viste ortografiche, collisioni visibili, conteggio esatto, profilo braccia e wrist socket, correzioni mirate.
---

# QA prima di ogni consegna
Checklist obbligatoria:
0. Conteggio/età: confronta i ROOT nuovi rispetto all'inventario iniziale con la richiesta. Singolo = uno, adulto default salvo bambino; non creare un modello di confronto salvo richiesta. Non eliminare personaggi preesistenti. Se si consegna un file separato, deve avere soltanto le figure richieste.
1. Confronta quote da geometry.json con misure reali in mm (bounds per ruolo, altezza assemblato, distanza attacchi). Scale=1, origin sui pivot, nessun transform negativo. Adulto↔child: differenza quota 4.4, geometria superiore uguale (verifica dal catalogo o dalle misure; non assemblare l'altra figura solo per dimostrarlo).
2. Ispeziona mesh closed quando devono essere solidi: non-manifold, zero area, vertici duplicati, facce invertite. Le decals possono essere superfici aperte intenzionalmente. Mesh chiuse separate e incastri interni legittimi non sono automaticamente errore. Controlla intersezioni visibili.
3. Materiali assegnati, bevel proporzionato, deformazioni/shading, stampa aderente, no primitive grezze. Confronta screenshot front/side/back/3-4 a stessa scala ortografica e luce neutra. Non confondere visualizzazione prospettica con errore di quote.
4. Verifica silhouette, C-hand aperta, profilo gamba/piede, testa cilindrica e simmetria; piedi al suolo.
   - BRACCIO: close-up ortografico lato + fronte. Un solo gomito raccordato, spalla compatta e taper uniforme. Misura sulle mesh reali in coordinate spalla: upper rear tilt 15–33°, lower forward tilt 13–30°, somma 34–54° (target 45°); centrolinea max Y 0.85–1.75 mm, |X| al gomito almeno 2.35 mm. Confronta ARM_REFERENCE.md. Non accettare zig-zag acuto, ondulazioni o braccio quasi verticale. Verifica profilo v004 (non solo ID).
   - POLSO: close-up lato/fronte/3-4. Cuff piano normale allo stelo inclinato (non obbligatoriamente orizzontale). Asse +Z locale mano coassiale al foro; gap lungo asse ≥0.10 mm, target 0.20. Usa BVH su mesh valutate per intersezioni sleeve↔clamp e sleeve↔stem, e verifica la cavità cieca. Se fallisce correggi manica/foro e orientamento neutro mano, senza cambiare posizione del pivot.
   - MANO: misura profondità della sola mesh clamp valutata in coordinate locali mano (Y): 4.0 ±0.10 mm, centro -0.20 ±0.10 mm. Mantieni il diametro, apertura, stelo e pivot. Controlla front/lato/3-4 e gap con braccio v004; rigetta la vecchia profondità 2.2 mm. Per revisione solo mani, verifica che tutti gli altri componenti e trasformazioni siano identici. Se il nuovo clamp interferisce, correggi esclusivamente la presa o fermati; non modificare maniche, stelo o posa già approvati.
   - Anche se il render generale appare corretto, un dente rosso sulla mano o una curva a zig-zag sono errori bloccanti.
5. Attacchi: test rotazioni su copia se si tratta di personaggio pronto per rig; verifica posa neutra al termine. Non toccare i master. Se manca una vista, non segnare pass.
6. Esegui Tools/audit_scene.py (filtra collection del personaggio se presente), leggi report e interpreta warning; è verifica automatica parziale, NON sostituisce l'occhio. Registra screenshot, misure, revisioni e problemi in Work/QA/<task>.
7. Correggi solo difetto rilevato, riesegui test; massimo 2 iterazioni mirate. Stato validated solo dopo QA visivo e numerico. approved richiede esplicita approvazione umana.

8. Gate di consegna: un vero .blend salvato in Work/Generated/<task>, path verificato, byte non zero. Per finale, finalizer deve riaprire con una sola figura e mesh presenti; verifica Action richieste e risorse locali. Un render PNG non è una consegna di modello. Non aggiungere record personaggio in CATALOG; report e immagini sono opzionali accanto al file personale.
