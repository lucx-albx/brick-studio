---
name: lego-core
description: Gestione libreria tecnica, Work temporaneo e personaggi personali autonomi; carica per ogni task.
---

# Procedura obbligatoria
1. Leggi AGENTS.md, Standards/WORKFLOW.md, geometry.json, ASSET_CONTRACT.md; carica solo skill necessarie. Verifica CATALOG con Tools/catalog_audit.py. Solo parti, skeleton senza mesh e Action isolate sono nel catalogo.
2. Distingui nuovo personaggio, revisione di input esplicito, nuova parte tecnica e scena. Default un adulto; child solo se specificato. Non usare figure finite come base, non sfogliare Assets/Characters o Archive per trovare template. Non duplicare figure non richieste.
3. Per nuovo personaggio Tools/assemble_character.py usa singoli pezzi, non scene assemblate. Per revisione usa solo file esplicito o un unico file Work/Input. Salva in Work/Generated prima dei dettagli e prima delle immagini. Non alterare file fonte.
4. I personaggi, anche approvati, sono personali; non inserire ID, path o dependencies nel catalogo. Nessun record Work. Non modificare libreria tecnica per una personalizzazione. Se l'utente vuole salvare un nuovo componente riusabile, esporta solo quel pezzo e aggiungi ID/versione, dopo QA. Per spostamento tecnico usa catalog_audit --relocate con hash uguale. Non cancellare record attivi senza verificare dipendenze.
5. QA, salva file .blend reale, finalizza/riapri su copia autonoma con Tools/finalize_character.py. Se l'utente vuole finale, dest. esplicita o Assets/Characters/<Adult|Child>/<nome>; non riscrivere CATALOG. Comunica conteggio, path effettivo, byte, controlli, problemi. Nessuna dichiarazione non verificata.
