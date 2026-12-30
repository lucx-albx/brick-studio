# BrickStudio — contratto rig universale v001

## Rigidity e scopo
La modellazione v005 resta invariata (braccia v004 e mani v002). Le animazioni attuali Walk/Run v002 in Assets/Rigs/Animations/Minifig_Separate_v002 sono sorgenti originali approvate, animate sui pivot Empty con Action a più slot. Non cancellarle, non modificare keyframe o rigenerare il movimento per la migrazione. Non usare append di Action a più slot su un'armatura: convertire il moto valutato dei pivot su singole ossa tramite Tools/migrate_rig_library.py.

## Scheletro normativo
Un'armatura per personaggio, con un osso per ciascun pivot, nomi esatti:
```
ROOT
└── hips
    ├── torso
    │   ├── head
    │   ├── arm.L
    │   │   └── hand.L
    │   └── arm.R
    │       └── hand.R
    ├── leg.L
    └── leg.R
```
Le ossa non sono connesse geometricamente, per mantenere l'origine di ogni pivot. Rest matrix = matrice del pivot neutro del master in spazio armatura. Il +Y dell'osso segue +Y locale del pivot (ossa-marker non orientate arbitrariamente lungo l'arto). Swing spalle/anche sull'X locale, yaw testa e torsione del polso sullo Z locale. Il polso mantiene la posa inclinata v004. Niente gomiti/ginocchia extra. Matrici locali e gerarchia, non nomi soltanto, devono essere identiche tra adulti. Mantieni root e armatura all'identità nella posa di riferimento; animazione root bob Z, traslazione orizzontale separata sull'oggetto armatura/actor.

## Mesh
Mesh individuali, materiali, stampa, geometria e trasformazioni mondiali in rest preservate. Parent all'armatura e Armature modifier con un unico vertex group omonimo all'osso, peso 1.0 per tutti i vertici della parte. Niente auto weights, merge, scale di compensazione o deformazioni elastiche. Decals seguono l'osso della parte. Accessori rigidi possono essere associati allo stesso osso. La migrazione si esegue su copia nuova, non sul master.

## Animazioni
- Adult: Action a singolo slot armatura; canali pose.bones["nome"].location e rotation_quaternion, 24 FPS.
- Walk v002: 24 frame di ciclo, chiusura f25=f1; Run v002: 16 frame, chiusura f17=f1. Keyframe conservati mediante campionamento del movimento effettivo a ogni frame. Posizioni orizzontali ROOT a zero, bob verticale mantenuto.
- Libreria: Assets/Rigs/Universal_v001/Adult.blend (template riggato, una sola figura, in posa neutra); Assets/Animations/Adult/Walk_v001.blend e Run_v001.blend (datablock Action, non scene da aprire). Caricali per nome con Tools/apply_rig_action.py. Non importare un personaggio extra per usare un'animazione.
- Child: stessi nomi e struttura, rest matrix derivata dal child effettivo (gambe 4.4 mm più corte). I file adult non sono clip child certificate: adattare bob e lunghezza del passo, verificare piedi, collisioni e loop prima di registrare clip child distinte.
- A ogni nuova clip salvare Action isolata + metadati FPS, range, loop, age, rig_id, in_place; non caricare o unire scene intere.
- Godot futuro: armature/mesh/Actions da copia, test import/export GLB e scala, non dichiarare compatibilità prima del test in un progetto Godot.

## QA e versionamento
Esegui migrazione in processo Blender separato con versione >= a quella delle sorgenti. Confronta per frame matrici delle ossa, posizione campione dei vertici, loop, bob e contatto piedi. Non alterare le geometrie approvate; condividi Action tra figure compatibili. Lo stato resta draft fino a QA anche visivo; non promuovere nuovo rig ad approved senza approvazione umana; gli originali restano disponibili. Non salvare i master in Work, ignora Work/Exports; salva asset permanenti in Assets. Gli script di produzione stanno in Tools.
