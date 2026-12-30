---
name: lego-brick-building
description: Modella e assembla mattoncini, plate, tile, pezzi speciali, oggetti e ambientazioni originali sulla griglia compatibile.
---

# Mattoncini ed ambientazioni
1. Leggi la griglia dal JSON. Cerca asset approvato con dimensione/tipo; append/instance prima di creare.
2. Corpo NxM: dimensioni X=N*pitch-clearance, Y=M*pitch-clearance. Altezza body 9.6 brick, 3.2 plate. Stud sopra il body, centri X=(i-(N-1)/2)*pitch, Y analogo. Pivot centro inferiore. Tile senza stud.
3. Fondo cavo dove visibile, pareti/spessore dal JSON, raccordi e superfici ABS; crea tubo interno solo se necessario. Non modellare logo o fori inutili. Evita z-fighting e stud fluttuanti. Non rigenerare una mesh per ogni colore.
4. Costruzioni: usa coordinate intere in pitch o 1/2 pitch solo per pezzi compatibili, livelli in plate height. Non sommare stud height al livello successivo. Controlla appoggio, collisioni visibili, volumi. Instanzia collection/mesh per elementi ripetuti (scene leggere).
5. Accessorio o oggetto speciale: profilo, dimensioni e socket definiti, mani e pin compatibili; no compenetrazione fuori attacco. Mantieni parti mobili in collection separate. Procedi modulo per modulo.
6. Registra nel catalogo tipo, studs, body_height, pivot, stato/versione. Mostra vista ortografica e tre quarti.
