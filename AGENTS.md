# Brick Studio — regole del progetto (v007)

Obiettivo: serie animata originale con personaggi modulari Blender, parti riutilizzabili e animazioni condivise. Leggi Standards/WORKFLOW.md: è vincolante. Il file Assets/CATALOG.json è solo libreria tecnica, non registro dei personaggi.

## 1. Separazione non negoziabile
- Assets/Parts, Assets/Rigs (solo skeleton), Assets/Animations (solo Action): risorse tecniche. Risolvi dal catalogo, esegui Tools/catalog_audit.py prima di riusare. Non modificare master o Action in-place. Versionare nuove parti riutilizzabili solo su richiesta/approvazione.
- Assets/Characters e file finali fuori progetto: risorse PERSONALI. Mai inserirle, referenziarle o aggiungere dipendenze in CATALOG.json. L'utente può rinominarle, spostarle ed eliminarle. Non aprire/duplicare/scansionare un personaggio finito per generarne un altro. Solo modifica del file esplicitamente indicato dall'utente.
- Archive è un backup storico sigillato. Non leggere vecchie skill/cataloghi o usare scene da Archive.
- Work/Input: input espliciti in sola lettura; Work/Generated/<task>: vero file .blend di lavoro; Work/QA/<task>: evidenze. Tutto Work è temporaneo. Non cancellare input e altri task. Gli output definitivi devono essere autonomi e non dipendere da Work, Archive o risorse esterne.

## 2. Conteggio vincolante
- Un personaggio = 1 adulto di default; bambino specificato = 1 bambino. Entrambi solo se espressamente richiesti. Non creare confronti o copie non richieste. Quando modifichi figura esistente, mantieni numero/età. Non eliminare scene o figure preesistenti. Se serve un nuovo file, usa processo Blender separato o nuova scena dopo backup.
- Iniziando un personaggio nuovo, usa Tools/assemble_character.py: append dei singoli componenti da Assets/Parts, non di un personaggio o scene complete. Riusa algoritmi e parti standard. Se richiesta forma nuova specifica, usa geometria matematica (Tools/build_starter.py solo bootstrap) per la sola parte mancante. Non usare media/tool esterni senza richiesta.

## 3. Modellazione
- Leggi Standards/geometry.json, ASSET_CONTRACT.md, ARM_REFERENCE.md, HAND_REFERENCE.md; carica lego-core, lego-character-modeling, lego-precision-modeling, lego-quality-assurance. Se tool skill indisponibile, leggi SKILL.md direttamente.
- Adulto e bambino condividono tutte le parti tranne gambe. Altezza adult 40.0 mm, child 35.6 mm (senza copricapo). Quote in mm, Blender 0.001 unit/mm. Usa char_arm_l_v004/r_v004, char_hand_c_grip_v002. Braccio singolo gomito moderato circa 45° (34–54°), polso inclinato, cuff ortogonale allo stelo. Mano v002 presa 4.0 mm lungo Y locale, pivot/stelo invariati. Niente v001–v003 braccia o mano v001. Personalizza materiali, decal e accessori solo su copie locali, senza toccare forma e pivot approvati.
- Controlla viste, quote, simmetria, intersezioni e mesh. QA geometrico con audit_scene.py sul modello a pivot. Registra evidenze. Massimo due correzioni mirate; se ancora fallisce, fermati e dichiara il problema.

## 4. Rig e animazione (solo su richiesta)
- Leggi Standards/RIG_CONTRACT.md e lego-rig-animation. Usa Skeleton.blend (nessuna mesh) + singole parti, mai import di personaggio completo. Adulto usa rig_brickstudio_adult_v001, 10 ossa, rest matrix RigSpec.json. Parti rigidamente pesate a un osso. Carica Walk/Run esistenti solo con Tools/apply_rig_action.py; non rigenerarle. Rest matrix child diversa: solo se richiesta, non scalare adulto.
- Asset personali non devono essere dipendenze del rig o delle Action. Clip trasferibili per schema rig, indipendentemente da nome, percorso e personaggio.

## 5. Salvataggio obbligatorio
- Appena assemblata la base salva un .blend in Work/Generated/<task>, poi salva dopo le modifiche, prima dei render. Verifica file su disco. Non dichiarare successo basandoti su sole immagini.
- Per consegna definitiva (richiesta o approvazione): Tools/finalize_character.py in processo Blender separato, destinazione scelta dall'utente o Assets/Characters/<età>/<nome>/<nome>.blend. Salva, pack risorse, riapri e verifica una figura e mesh presenti; se richieste Action, verifica datablock presenti. No catalogo per personaggi. Non sovrascrivere file esistente; nuova versione o conferma.
- Se un tool MCP stampa tag anziché eseguirli, fermati/correggi configurazione o usa chiamate brevi reali. Mai dichiarare operazioni non riuscite. Leggi il report, verifica visivamente e consegna percorso esatto effettivo.
