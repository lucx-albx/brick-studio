# BrickStudio — contratto rig universale v001 (skeleton-only)
Il rig è una risorsa tecnica indipendente dal corpo. Assets/Rigs/Universal_v001/Skeleton.blend contiene esattamente un'armatura senza mesh/Action. RigSpec.json conserva le matrici rest e i metadati timing dell'armatura adulta già approvata. Il nuovo file skeleton è verificato numericamente, non un nuovo design di rig. Non dipende da alcun file di personaggio.
Le Action Walk/Run approvate sono conservate byte-identiche in Assets/Animations/Adult/; le vecchie scene animate e la migrazione sono solo backup in Archive, mai input per nuovi personaggi.

## Gerarchia 
ROOT -> hips -> torso -> head/arm.L/arm.R -> mani; hips -> leg.L/leg.R.
Rest matrix dell'osso = matrice pivot neutro. Ossa marker non connesse, +Y osso = +Y locale pivot, swing X locale, yaw testa e torsione mano Z locale; stelo inclinato v004. Nomi e gerarchia identici tra adulti. Nessun gomito/ginocchio extra. Root bob Z; traslazione orizzontale sull'oggetto armatura/actor.

## Binding
Tools/assemble_character.py assembla singole parti e bind_adult() verifica le rest matrix. Parent mesh all'armatura, un Armature modifier e un gruppo peso 1.0 per tutti i vertici della parte. Preserva world transform, dati mesh, materiali locali. Decal e accessori seguono l'osso relativo. Non importare template con corpo e non usare file personaggi personali come dipendenze. Child da costruire solo su richiesta (4.4 mm di differenza altezza gambe, stessi nomi ossa, retarget passo/bob da verificare).

## Action
- Walk_v001: BrickStudio_Adult_Walk_v001, 24 FPS, frame 1–24, key di chiusura 25.
- Run_v001: BrickStudio_Adult_Run_v001, 24 FPS, frame 1–16, key di chiusura 17.
- Entrambe in-place, slot armatura singolo, canali location e quaternion. Carica solo Action con Tools/apply_rig_action.py, che compara rest matrix e rig_id. Mantieni fake_user per inclusione nel .blend personale. Non rigenerare clip approvate.
- Crea Action nuove e registrale solo se l'utente vuole riutilizzo; verifica movimento, loop, contatto piedi, collisioni. Il rig resta indipendente dai file finali. Compatibilità Godot non dichiarata prima del test.
