"""Append an Action only, without loading another character. Works via Blender MCP."""
from pathlib import Path
import json
import bpy

def apply_rig_action(project_root, armature, clip, *, set_timeline=False, allow_draft=False, activate=True):
    root=Path(project_root).resolve()
    if isinstance(armature,str): armature=bpy.context.scene.objects.get(armature)
    if not armature or armature.type!="ARMATURE" or armature.name not in bpy.context.scene.objects:
        raise ValueError("Select exactly one armature in the current scene")
    if armature.get("rig_id")!="rig_brickstudio_adult_v001" or clip not in {"Walk","Run"}:
        raise ValueError("Only compatible adult v001 rig and Walk/Run v001 supported")
    report=json.loads((root/"Assets/Rigs/Universal_v001/RigSpec.json").read_text(encoding="utf-8"))
    bones=armature.data.bones
    if {b.name for b in bones}!=set(report["rest_matrices"]): raise ValueError("Bone set differs")
    parents={"ROOT":None,"hips":"ROOT","torso":"hips","head":"torso","arm.L":"torso","hand.L":"arm.L","arm.R":"torso","hand.R":"arm.R","leg.L":"hips","leg.R":"hips"}
    for role,expected in report["rest_matrices"].items():
        if (bones[role].parent.name if bones[role].parent else None)!=parents[role]:
            raise ValueError("Incompatible bone hierarchy: "+role)
        if max(abs(bones[role].matrix_local[i][j]-expected[i][j]) for i in range(4) for j in range(4))>1e-6:
            raise ValueError("Incompatible rest matrix: "+role)
    meta=report["clips"][clip]
    entryid="anim_brickstudio_adult_"+clip.lower()+"_v001"
    catalog=json.loads((root/"Assets/CATALOG.json").read_text(encoding="utf-8"))
    entry=next((x for x in catalog["assets"] if x["id"]==entryid),None)
    if not entry or (entry["status"]!="approved" and not (allow_draft and entry["status"] in {"draft","validated"})):
        raise ValueError("Action not approved/registered; use allow_draft only for QA")
    path=(root/entry["file"]).resolve()
    if entry.get("scope")!="action" or not path.is_relative_to(root/"Assets/Animations") or not path.is_file():raise ValueError("Invalid technical Action path")
    name=meta["action"]
    current=bpy.data.actions.get(name)
    if current and current.get("rig_id")!="rig_brickstudio_adult_v001":
        raise ValueError("Action name occupied by noncompatible datablock")
    if not current:
        with bpy.data.libraries.load(str(path),link=False) as (src,dst):
            if name not in src.actions: raise ValueError("Missing Action")
            dst.actions=[name]
        current=dst.actions[0]
    slots=getattr(current,"slots",[])
    if len(slots)>1: raise ValueError("Expected one armature Action slot")
    current.use_fake_user=True
    if not activate:return current
    armature.animation_data_create()
    armature.animation_data.action=current
    if len(slots)==1 and hasattr(armature.animation_data,"action_slot"):
        armature.animation_data.action_slot=slots[0]
    if set_timeline:
        scene=bpy.context.scene; scene.render.fps=meta["fps"]; scene.render.fps_base=1
        scene.frame_start,scene.frame_end=meta["frames"]; scene.frame_set(scene.frame_start)
    return current
