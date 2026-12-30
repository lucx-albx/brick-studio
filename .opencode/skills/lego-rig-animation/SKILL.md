---
name: lego-rig-animation
description: Applica skeleton senza mesh e Action isolate ai personaggi autonomi, riuso animazioni, QA rigido e futuro export.
---

# Rig universale — nessun personaggio nel rig
1. Leggi Standards/RIG_CONTRACT.md, WORKFLOW.md e CATALOG. Non modificare geometria v005, braccia v004 e mani v002. Solo rig/animazione esplicitamente richiesta.
2. Usa Assets/Rigs/Universal_v001/Skeleton.blend, solo una armatura con 10 ossa, nessuna mesh, nessuna Action. Matrici approvate originali in RigSpec.json. Il file skeleton ricostruito è validated numericamente; usa allow_draft=True per QA. Non aprire vecchie scene né file in Archive. Il rig non dipende da un personaggio finito.
3. Assembla singole parti con Tools/assemble_character.py e personalizza copie locali. Se rig richiesto, bind_adult() verifica tutti i pivot neutri e lega rigidamente ogni mesh a un osso con peso 1; non cambia la geometria. Puoi usarlo come passo separato dopo personalizzazione. Per nuovi accessori a rig creato, parent all'armatura e gruppo unico all'osso relativo, peso 1, preserva world transform.
4. Un'armatura adulta con rig_id rig_brickstudio_adult_v001 e rest matrix identiche usa Tools/apply_rig_action.py per Walk/Run già approvate. activate=False carica una Action nella libreria locale senza cambiare quella attiva; fake_user conserva entrambe. set_timeline=True solo per preview singolo; Walk 1–24, Run 1–16. Nessun personaggio extra e nessuna rigenerazione delle clip. Regole per clip nuove: singola Action (slot armatura), fps, range, loop, rig ID, root motion; registrare solo Action che l'utente richiede riutilizzabile.
5. Child: stessa gerarchia, rest matrix child; non scalare rig adulto né imporre clip adulto. Crea rig e adatta animazioni solo quando richiesto.
6. QA: geometria a pivot prima del binding, su rig verifica gerarchia/rest, gruppi/mesh rigide, loop e piedi, visuale. Non usare l'audit pivot come prova sullo scheletro. Finalizer salva e riapre .blend autonomo con Action richieste; nessun link, nessun record personaggio. Non sovrascrivere sorgente. Export Godot solo su richiesta e dopo test effettivo.
