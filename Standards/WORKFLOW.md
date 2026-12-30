# Separazione obbligatoria — Brick Studio v007

## Libreria tecnica: percorsi stabili
Assets/CATALOG.json contiene esclusivamente singole parti, skeleton senza mesh e Action isolate.
- Assets/Parts: singole collection da append (testa, busto, braccia, mani, gambe, bacino, mattoncini/accessori).
- Assets/Rigs: armature indipendenti, senza mesh di personaggio.
- Assets/Animations: Action, non scene complete.
- Verifica SHA, path e dipendenze con python Tools/catalog_audit.py. Per spostamento tecnico autorizzato usa --relocate ID NUOVO_PERCORSO (file byte-identico); nuova geometria = nuova revisione e QA.
- Non aggiungere personaggi completi, scene di episodio, file finali, percorsi esterni o Work al catalogo, neppure draft. Non registrare automaticamente accessori creati per un singolo personaggio; se l'utente ne chiede il riuso, esporta SOLO il componente isolato con nuovo ID e approvazione.
- Archive/Legacy_Technical_v006.zip è backup storico, non libreria. Non leggerlo per cercare asset o istruzioni.

## Personaggi personali: nomi e percorsi liberi
Assets/Characters/Adult e Child sono directory di consegna personali; l'utente può rinominarle, spostarle, eliminarle o salvarle fuori progetto. Nessun puntatore operativo da catalogo, rig o Action verso un .blend di personaggio. Non usare o scansionare file personali per creare altri personaggi. Eccezione: file esplicitamente indicato dall'utente da modificare o duplicare.
- Il file personale è autonomo: mesh/materiali/texture necessarie packed, rig e Action richieste interne/locali; nessun Link a file tecnici. La compatibilità rig usa rig_id e rest matrix, mai un path al personaggio. fake_user per Action.
- Su approvazione o richiesta di salvataggio definitivo, salva nuova copia al percorso scelto (default Assets/Characters/<Adult|Child>/<nome>/<nome>.blend). Non modificare catalogo per consegna privata.
- Prima della consegna esegui Tools/finalize_character.py da processo Blender separato con versione compatibile; verifica salvataggio e riapertura. Non sovrascrivere input. Se save/reopen fallisce, segnala il blocco: nessun modello pronto basato solo su immagini. Per revisione successiva copia il .blend in Work/Input oppure indica esplicitamente il file.

## Work: temporaneo e obbligatorio per i task
- Work/Input: input espliciti in sola lettura. Se un solo .blend presente e l'utente chiede revisione del file in Work, usa quello; se più file chiedi quale.
- Work/Generated/<task>/<nome>.blend: ogni nuova figura/variante deve avere almeno un vero checkpoint prima di dettagli estesi/render, e salvataggio dopo gli interventi. Versionare se esiste. Non usare solo scena live o QA PNG. Verifica file, byte, mesh count.
- Work/QA/<task>: immagini, report numerico non riferito dal catalogo. Copia eventuali QA desiderati accanto al file finale; nessun puntatore obbligatorio. Svuotare manualmente solo dopo riapertura indipendente; conservare .gitkeep. Non ripulire altri task.

## Flusso nuovo personaggio
1. Verifica CATALOG; crea scena/file di lavoro nuovo, non cancellare scena live altrui. Tools/assemble_character.py carica separatamente i pezzi standard per ruolo, assembla SOLO età e quantità richieste. Se richiesta una forma nuova usa build_starter / modellazione solo per ciò che manca in Work.
2. Personalizza copie locali: colori, decals, accessori, faccia, dettagli; mantieni forma standard. Salva checkpoint vero. Nessun catalogo per figura.
3. Solo se richiesta animazione: append skeleton senza mesh e lega parti con peso 1; carica solo Action isolate. Non riusare scene complete. Per child, rig specifico da creare su richiesta, rest matrix child.
4. Verifica salvataggio e riapertura, comunica percorso effettivo e stato. Per finale usa finalizer e salvataggio separato; file personale spostabile ovunque senza rompere libreria.

## MCP
Chiamate effettive brevi e mirate; non stampare chiamate XML. Se falliscono, salva checkpoint manualmente o con processo Blender separato autorizzato. Non inventare successo. Una scena già contenente il personaggio richiesto è lavoro in corso: non duplicare, controllare stato e continuare dopo backup.
