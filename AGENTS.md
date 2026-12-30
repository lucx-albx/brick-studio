# LEGO Studio — regole del progetto

Obiettivo: creare personaggi e ambientazioni originali in stile mattoncini per una serie animata, usando Blender MCP + Python, con parti coerenti e riutilizzabili. Prima priorità la qualità geometrica e la libreria; animazione/esportazione solo su richiesta.

## Conteggio personaggi — vincolo bloccante
- Crea **esattamente** il numero e il tipo richiesti. "Un LEGO", "un personaggio" o richiesta singolare senza età = 1 adulto di default; "un bambino" = 1 bambino. Se si modifica un personaggio esistente, mantieni età e numero degli elementi selezionati.
- NON creare mai l'altro tipo per confronto, dimostrazione, QA, staging o anteprima della scena utente. Adulto e bambino insieme solo con richiesta esplicita di entrambi. Riutilizzare parti infantili/adulte della libreria non significa assemblare entrambe le figure.
- Prima della creazione, annota numero/tipo. Dopo, conta i nuovi ROOT/collection dei personaggi (anche nascosti): se extra, annulla soltanto gli extra creati dal task dopo averli identificati. Mai cancellare figure preesistenti di cui l'utente non ha chiesto la rimozione. Se deve restare un'unica figura nella consegna, crea una nuova scena/file isolato anziché eliminare gli altri oggetti.
- Se l'utente dice "da zero", crea davvero una nuova scena/file con le parti richieste dal generatore aggiornato; non aprire o duplicare i vecchi Character_Candidates.blend. Riusa algoritmi/quote (non scene preassemblate). Usa esclusivamente il profilo v004 per le braccia classiche; v001/v002/v003 sono superati. Esegui Tools/build_starter.py in un nuovo processo Blender con output nuovo ed età esplicita, oppure richiama gli helper aggiornati via MCP senza riprogettare il braccio.
- Il generatore è una utility per bootstrap, non per ogni personaggio. Default `--age adult`; `--age child` quando richiesto; `--age both` solo confronto esplicito. Non aprire la vecchia scena comparativa Starter_v001 per creare un singolo personaggio.
- Non aggiungere copie di debug alla scena consegnata. Conta e verifica prima di salvare.

## Obbligatorio
1. Risolvi la root del progetto. Leggi Standards/geometry.json, Standards/ASSET_CONTRACT.md e, per i personaggi, Standards/ARM_REFERENCE.md e Standards/HAND_REFERENCE.md. Carica le skill OpenCode pertinenti tramite il tool skill; se indisponibile, leggi direttamente .opencode/skills/<nome>/SKILL.md. Usa lego-core sempre, lego-quality-assurance prima di approvare.
2. Ispeziona Assets/CATALOG.json e i file esistenti prima di modellare. Integra solo ID nuovi da Assets/Staging/ArmResearch_v004/catalog_patch.json e Assets/Staging/HandResearch_v005/catalog_patch.json (mai sostituzione completa). Per nuovi classici usa esclusivamente char_arm_l_v004 e char_arm_r_v004 o il generatore v004; non recuperare v001/v002/v003 anche se presenti nel catalogo. Salvo richiesta esplicita da zero, append/riusa parti compatibili senza ridimensionarle. Candidati draft sono usabili in Work/Scenes, non approvati automaticamente; richiedono QA e approvazione umana per diventare master.
3. Per qualsiasi nuova geometria costruisci soltanto ciò che manca con Blender MCP e bpy. Non limitarti a dare codice/testo: esegui le operazioni, verifica esiti. Nessun download, generatore 3D esterno, plugin o tool aggiuntivo senza richiesta.
4. Adulti e bambini condividono tutte le parti, eccetto la lunghezza delle gambe. Non scalare testa, mani, torso, spalle o tutto il personaggio.
5. Per braccia/polsi applica arm_v004_socket() e la posa neutra della mano dal JSON. Profilo classico: spalla compatta, gomito singolo arrotondato, piega laterale circa 45° (34–54° ammessi), segmento superiore leggermente indietro e quello inferiore in avanti. Non accentuare a zig-zag, non appiattire né ondulare. Boccola circolare inclinata e coassiale all’avambraccio e allo stelo; il bordo è piano in coordinate locali del polso, NON orizzontale nel mondo. Mantieni posizioni dei pivot; orienta il polso come nel generatore. Verifica gap e intersezioni. Usa geometria matematica e i riferimenti documentati; niente geometria importata, curve a occhio o primitive abbozzate.
5a. Mani classiche: usa char_hand_c_grip_v002 o hand_arc() aggiornato. Profondità della sola presa lungo Y locale 4.0 mm (±0.10), centro -0.20; non scalare la mano completa. Invariati diametri, apertura, stelo, pivot, rotazione neutra e braccia v004. Se l’utente chiede di correggere solo le mani, modifica esclusivamente la mesh clamp usando Tools/replace_hand_revision.py su una copia compatibile; non rigenerare il personaggio.
6. Crea copie/versioni in Work/Generated/<task> o Assets/Staging; input di sola lettura. Non cancellare scene, file preesistenti o pezzi senza permesso. Se la scena è aperta in Blender, controlla contenuto e salva una copia prima di interventi distruttivi.
7. Applica scala, normali corrette, bevel proporzionato, naming e pivot; parti rigide separate. QA: screenshot/render front, side, back, 3/4, controllo numerico e simulazione snodi se richiesta. Non dichiarare qualità se non verificata; registra errori.
8. Correggi solo il componente non conforme; massimo due cicli mirati per fase. Se ancora fallisce, salva draft e chiedi indicazione. Mai loop di analisi. Registra evidenze in Work/QA/<task>. Non segnare approved autonomamente: chiedere al proprietario.

## Riutilizzo rig e animazioni
- Personaggi approvati, rig e Action riutilizzabili DEVONO risiedere in Assets, mai in Work (ignorato in Git). Il master adulto approvato è copiato byte-identico in Assets/Characters/Adult/Classic_v003. Usa Tools/register_rig_library.py per aggiornare il solo percorso nel catalogo.
- Se richiesta animazione, leggi Standards/RIG_CONTRACT.md e carica lego-rig-animation. Le sorgenti Walk/Run approvate sono in Assets/Rigs/Animations/Minifig_Separate_v002. Non riscriverle: la migrazione numerica a osso unico per parte è Tools/migrate_rig_library.py, eseguita una sola volta su copie con Blender compatibile. Dopo migrazione e approvazione riusa il rig e Action, non generare nuovi rig per ogni adulto.
- Non toccare la geometria già approvata; non convertire automaticamente figure non richieste. Rig child solo su richiesta e clip adattate. Le animazioni per il prossimo episodio si assemblano da una libreria Action, non da copie di personaggi preanimati.

## Percorsi e strumenti
- Standards: quote e contratto; References: riferimenti.
- Assets/Parts: master approvati, divisi per parte. Assets/Staging: candidati; CATALOG.json è l'indice.
- Tools: script riutilizzabili. append_asset.py carica collection esatte dal catalogo senza ricreare geometria. build_starter.py produce candidati in Work/Generated, non richiede librerie esterne. audit_scene.py è un controllo automatico parziale.
- Scenes e Episodes: composizioni; Assets/Characters: template; Assets/Rigs: template universali; Assets/Animations: Action isolate. Assets/Rigs/Animations conserva i sorgenti storici approvati, senza deformare il master.
- Work: iterazioni/QA; Exports: output, mai fonte.
- Non usare AGENTS.md come scorciatoia: le skill definiscono la procedura e i criteri dettagliati.

Mantieni il contesto snello: leggi solo le skill necessarie e le parti del catalogo rilevanti. Operazioni brevi e verificabili, in ordine. Aggiorna il catalogo con percorso, ID, revisione, stato e dipendenze degli asset effettivamente creati.
