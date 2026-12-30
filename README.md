# Brick Studio v007 — libreria tecnica separata dai personaggi

Apri questa cartella in OpenCode. Leggi AGENTS.md e Standards/WORKFLOW.md. Il progetto mantiene le proporzioni v005 già approvate (braccia v004, mani v002).

## Struttura
- Assets/Parts: singoli pezzi (testa, torso, arms, hands, hips, legs, bricks); solo questi si riutilizzano.
- Assets/Rigs/Universal_v001/Skeleton.blend: solo armatura 10 ossa, nessun omino. RigSpec.json = rest matrix/test approvati.
- Assets/Animations/Adult: Action Walk/Run, separate.
- Assets/Characters: PERSONAGGI FINITI personali, puoi rinominare o spostare ovunque; non registrati nel catalogo.
- Work/Input: metti qui una copia del personaggio da modificare.
- Work/Generated: .blend di lavorazione obbligatorio; Work/QA: evidenze; entrambi temporanei, non dipendenze dei finali.
- Archive/Legacy_Technical_v006.zip: backup storico dei vecchi template, cataloghi, scene animate e prove; non usare come libreria.

## Per il tuo poliziotto
Nel tuo ZIP è presente Assets/Characters/Adult/Police_v001/Character_Police_v001.blend, non solo immagini. Il file è preservato byte-identico; QA è nella sottocartella QA. Aprilo direttamente da Blender 5.3 (File > Open). Se non vedi la figura cerca POLICE_Adult_v001 nell'Outliner e inquadra la selezione. Il modello base in Basic character/ è anch'esso conservato e non è più una dipendenza operativa. Ho salvato anche Character_Basic_Animated.blend, copia esatta del precedente rig completo con i datablock Walk/Run, come tuo file personale (nessun riferimento nel catalogo). Il file del poliziotto contiene datablock di mesh/rig ma non ho trovato le due Action Walk/Run nominate: se le desideri, finalizza con il comando sotto. I file 5.3 richiedono Blender compatibile; il workspace di riparazione aveva Blender 4.3.2 e non li ha potuti aprire.

## Nuovo personaggio
Controllo tecnico dalla root: python Tools/catalog_audit.py
Di' alla AI "Crea un singolo personaggio adulto [descrizione], usando solo parti singole. Salva un .blend in Work/Generated e personalizza i materiali e gli accessori; conserva invariato il catalogo." La skill usa Tools/assemble_character.py, da processo Blender separato o via MCP, poi personalizza le mesh locali. Non aprire personaggi finiti precedenti.

Esempio (il tuo effettivo path Blender):
    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 --python Tools/assemble_character.py -- --name NewPerson --age adult --rig
--rig solo se richiesto, aggiungi --clips Walk Run per caricare animazioni. Per bambino --age child senza rig adulto.

## Revisione
Copia un .blend esistente in Work/Input, indica quale all'AI. Deve lavorare su copia e salvare Work/Generated/<task>/<nome>.blend. QA prima di consegnare. Puoi spostare, rinominare, conservare o cancellare i tuoi finali liberamente.

## Salva il poliziotto con entrambe le Action
Usa un nuovo file, non sovrascrivere l'originale. Esempio:
    & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python-exit-code 1 --python Tools/finalize_character.py -- --input "Assets/Characters/Adult/Police_v001/Character_Police_v001.blend" --output "Assets/Characters/Adult/Police_v001/Character_Police_Animated.blend" --clips Walk Run --active Walk
Lo script apre la sorgente, controlla il rig, carica due Action locali, impacchetta risorse, imposta viewport e salva/riapre la destinazione. Deve stampare FINAL_REOPEN_OK; altrimenti non dichiarare successo. Non tocca il catalogo. Per verificare senza salvataggio, usa --input ... --verify-only. In animazione Run imposta timeline 1–16, Walk 1–24.

## Regole di manutenzione
Per cambiare path di *parte tecnica* (non personaggio) senza cambiare i byte, sposta il file e usa python Tools/catalog_audit.py --relocate ID nuovopercorso. Per nuova geometria tecnica crea nuova versione, QA e approvazione. Non rimuovere record attivo senza controllare dipendenze.
Non registrare mai un personaggio approvato nel CATALOG. Dopo riapertura indipendente dei file definitivi, puoi svuotare Work/Input, Generated e QA (mantieni .gitkeep). Non cancellare il progetto originale finché non hai verificato questa copia nuova.
