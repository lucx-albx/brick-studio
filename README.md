# LEGO Studio — template per OpenCode + Blender MCP

Questa cartella è una base di produzione per la tua serie animata originale in stile mattoncini. Non installa software, non usa servizi esterni e non sostituisce le configurazioni esistenti di Strata/OpenCode/Blender MCP.

## 1. Installazione sul tuo PC
1. Estrai **il contenuto** dello ZIP direttamente nella cartella LEGO che hai già creato. Non creare LEGO/LEGO_Studio_Template per errore. Verifica che AGENTS.md e la cartella nascosta .opencode siano nella root LEGO. Se hai già un AGENTS.md o un catalogo, fai backup e integra i contenuti manualmente invece di sovrascrivere.
2. Avvia il tuo ambiente Strata e OpenCode come al solito, aprendo la cartella LEGO come workspace. Apri Blender e Blender MCP.
3. Il modello leggerà AGENTS.md e troverà le skill progetto in .opencode/skills. Non serve cambiare modello, provider, temperature, context window o installare altri strumenti. Se non compaiono, controlla il percorso e riapri la cartella; altrimenti chiedi all'AI di leggere i SKILL.md pertinenti direttamente.

## 2. Come è organizzato
- Standards: quote e contratto geometrico/pivot; fonte unica del progetto.
- References: tavola multivista (guida estetica, quote stampate non ufficiali).
- Assets/Parts/Characters: Heads, Torsos, Arms, Hands, Hips, Legs/Adult e Legs/Child, Accessories. Qui vanno solo master approvati e versionati.
- Assets/Parts/Bricks: Bricks, Plates, Tiles, Special. Asset modulari sulla griglia.
- Assets/Characters, Faces, Materials, Rigs, Animations, Environments: risorse future approvate.
- Assets/Staging/Starter_v001: parte di esempio in bozza, riusabile come base di lavoro. 8 tipi di parte del personaggio (braccia L/R distinte), 6 tipi di mattoncini/plate/tile, più una scena comparativa adulto e bambino. I .blend delle singole parti contengono una collection appendibile, non scene complete. Per vederle in un file Blender: File > Append > file.blend > Collection > ASSET__id. Non premere Open sul singolo file libreria per visualizzarlo.
- Assets/CATALOG.json: ID, percorso, collection, stato e dipendenze. Non modificare la forma dei master per personalizzare un personaggio.
- Scenes, Episodes, Exports: output e futura produzione.
- Work/Generated, Work/QA: iterazioni e evidenze. Tutto ciò che è draft resta in staging o Work.

## 3. Inizia qui — revisione 5 (solo mano)
Apri `Assets/Staging/HandResearch_v005/Character_Candidates.blend` per vedere un SOLO adulto con braccia v004 invariate e mani v002 più spesse. Vedi Standards/HAND_REFERENCE.md. Vedi Standards/ARM_REFERENCE.md per fonti e criteri. Il vecchio Starter_v001 è una scena comparativa da usare solo se entrambi sono richiesti. Le revisioni braccia v001/v002/v003 sono superate. Nessun rig o animazione automatica.

Per qualsiasi nuovo personaggio:
> Leggi AGENTS.md, Standards/geometry.json e Standards/ARM_REFERENCE.md, carica lego-core, lego-character-modeling, lego-precision-modeling e lego-quality-assurance. Genera solo il personaggio richiesto. Per un modello da zero usa arm_v004_socket() e la posa neutra del polso del generatore; non aprire precedenti scene. Altrimenti riusa le parti compatibili, solo braccia v004 e mani v002. Verifica profilo, asse del polso e gap in close-up; salva una nuova versione di lavoro e chiedimi approvazione.

Per correggere una figura esistente, seleziona un solo ROOT, salva copia di lavoro, usa Tools/replace_arm_revision.py per sostituire le maniche e allineare la rotazione neutra delle mani alla nuova boccola. Mantieni mesh delle mani, posizioni dei pivot e resto del corpo. Se i pivot o le pose sono custom, fermati e usa lego-precision-modeling. Integra solo gli ID nuovi da Assets/Staging/ArmResearch_v004/catalog_patch.json senza sovrascrivere Assets/CATALOG.json. Stato draft fino ad approvazione.

Per modificare soltanto la mano su una figura v004, usa Tools/replace_hand_revision.py su una copia del personaggio; conserva gli steli, i pivot e ogni altra geometria. Integra solo il nuovo ID in Assets/Staging/HandResearch_v005/catalog_patch.json.

## 4. Generatore opzionale
Gli script in Tools funzionano solo con Blender Python (bpy). Non eseguire build_starter.py dentro una scena aperta: usa un **nuovo processo Blender in background**. Esempio PowerShell dalla root LEGO, sostituendo il vero percorso al tuo blender.exe:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" -b --factory-startup --python Tools/build_starter.py -- --output Work/Generated/starter_v005 --age adult
```

Aggiungi `--preview` per render QA con Cycles CPU. `--age adult` (default) = solo adulto; `--age child` = solo bambino; `--age both` = confronto solo su esplicita richiesta. Non lanciare il generatore per ogni personaggio, riusa i pezzi del catalogo. Il generatore rifiuta output già esistenti e non sovrascrive i master. Il catalogo candidato generato deve essere revisionato prima di integrarlo in Assets/CATALOG.json. L'audit può essere eseguito via MCP oppure:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" -b "Assets/Staging/HandResearch_v005/Character_Candidates.blend" --python Tools/audit_scene.py
```

Gli script sono stati provati con Blender 4.3.2 nel workspace. La versione Blender e il MCP del tuo PC vanno verificati da Qwen: nessun collegamento remoto o modifica al tuo PC è stata effettuata.

## 5. Prossimi passi
Prima verificare la testa, quindi busto, braccia/mani, bacino/gambe adult, gambe child; promuovere i master dopo approvazione. Poi creare personaggi, facce e accessori. Pensare ai rig solo quando le geometrie sono stabili. Le proporzioni baby sono una scelta della serie: stessa anatomia superiore, gambe più corte e articolabili; non equivalenza obbligatoria ai pezzi fisici. Per distribuzione commerciale verificare eventuali diritti su marchio e asset: usa personaggi e storie originali e non presentare la produzione come ufficiale.


## 6. Passaggio al rig universale v001
Il personaggio approvato è conservato in Assets/Characters/Adult/Classic_v003, copia esatta del master Work. I file Walk/Run già esistenti, approvati, restano intatti. Sono movimenti dei pivot Empty, non animazioni di ossa. Le nuove regole si trovano in Standards/RIG_CONTRACT.md e nella skill lego-rig-animation.

Dalla root, con Python normale:
```powershell
python Tools/register_rig_library.py
```
Questo aggiorna soltanto il riferimento del master, senza sostituire il catalogo con una copia vecchia. Poi usa lo stesso Blender che ha creato le sorgenti (file 5.3):
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3lender.exe" -b --factory-startup --python-exit-code 1 --python Tools/migrate_rig_library.py
python Tools/register_rig_library.py --rig
```
Sostituisci il percorso con quello reale del tuo Blender. La migrazione genera un solo template adulto, con le Action Walk/Run trasferite numericamente, e due librerie Action separate. Non sovrascrive i sorgenti né output esistenti; se fallisce fermarsi e leggere l'errore. L'audit numerico va integrato con QA visiva e approvazione utente prima di promuovere i nuovi asset. Usa Tools/apply_rig_action.py per aggiungere una sola Action a una sola armatura compatibile.
