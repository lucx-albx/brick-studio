"""Replace only the sleeve meshes and neutral wrist orientations of ONE compatible starter figure in Blender MCP.
Use an explicitly selected ROOT object in a saved WORK COPY, never an approved master.
Example (through Blender MCP execute Python):
  ns={}
  exec(compile(open(path,encoding="utf-8").read(),path,"exec"),ns)
  result=ns["replace_arms"](r"C:\\Projects\\LEGO", bpy.data.objects["adult/ROOT"])
  print(result)
No file writes, no second figure, no reparenting or pivot translations. Only neutral wrist orientation changes.
"""
from pathlib import Path
import bpy
import json
from mathutils import Vector, Quaternion

def replace_arms(project_root, figure_root):
    root_path=Path(project_root).resolve()
    if bpy.context.scene.get("asset_status")=="approved":
        raise RuntimeError("Work on a copy, not an approved master")
    if isinstance(figure_root,str): figure_root=bpy.data.objects.get(figure_root)
    if not figure_root or figure_root.type!="EMPTY" or figure_root.get("figure_age") not in {"adult","child"}:
        raise ValueError("Select exactly one canonical adult/child ROOT")
    if figure_root.name not in bpy.context.scene.objects: raise ValueError("ROOT is not in this scene")
    profile=json.loads((root_path/"Standards/geometry.json").read_text(encoding="utf-8"))["figure"]["arm"]["elbow_profile"]
    candidates=[]
    # Validate BOTH targets before changing ANY mesh in the scene.
    for side,sgn in [("L",1),("R",-1)]:
        ar=[o for o in figure_root.children_recursive if o.get("assembly_role")=="arm."+side]
        if len(ar)!=1: raise ValueError("Need one canonical arm."+side)
        ar=ar[0]
        sleeves=[o for o in ar.children if o.type=="MESH" and o.get("surface_role")=="curved_sleeve"]
        hands=[o for o in ar.children if o.get("assembly_role")=="hand."+side]
        if len(sleeves)!=1 or len(hands)!=1: raise ValueError("Missing canonical sleeve or hand: "+side)
        target=sleeves[0]; hand=hands[0]
        expected=(sgn*.004,-.00065,-.00960)
        if max(abs(a-b) for a,b in zip(hand.location,expected))>.00010: raise ValueError("Nonstandard wrist position: "+side)
        if len(target.modifiers) or target.data.shape_keys or len(target.material_slots)!=1 or target.material_slots[0].material is None:
            raise ValueError("Custom sleeve modifiers/shape keys/materials: manual revision needed")
        if target.location.length>.000001 or any(abs(v)>1e-5 for v in target.rotation_euler) or any(abs(v-1)>1e-5 for v in target.scale):
            raise ValueError("Noncanonical sleeve local transforms: manual revision needed")
        if not str(ar.get("asset_id","")).startswith("char_arm_"+side.lower()+"_") or hand.get("asset_id") not in {"char_hand_c_grip_v001","char_hand_c_grip_v002"}:
            raise ValueError("Noncanonical arm/hand asset: manual revision needed")
        axis=Vector(profile["stem_axis_left"]); axis.x*=sgn; axis.normalize()
        desired=Vector((0,0,1)).rotation_difference(axis)
        current=hand.matrix_basis.to_quaternion()
        if (min(current.rotation_difference(Quaternion()).angle, current.rotation_difference(desired).angle)>1e-4):
            raise ValueError("Nonneutral wrist pose: manual revision needed")
        if any(abs(v-1)>1e-5 for v in hand.scale):
            raise ValueError("Custom wrist scale: manual revision needed")
        if hand.animation_data or hand.constraints:
            raise ValueError("Animated/constrained wrist: manual revision needed")
        asset=f"char_arm_{side.lower()}_v004"
        entry=next(a for a in json.loads((root_path/"Assets/CATALOG.json").read_text(encoding="utf-8"))["assets"] if a["id"]==asset and a.get("scope")=="part")
        fp=(root_path/entry["file"]).resolve()
        if not fp.is_relative_to(root_path/"Assets/Parts"):raise ValueError("Invalid technical part path")
        if not fp.is_file(): raise FileNotFoundError(fp)
        candidates.append((side,ar,target,hand,desired,asset,fp))
    replacements=[]
    for side,ar,target,hand,desired,asset,fp in candidates:
        # Load library as unlinked data, so no additional character/visible collection appears.
        with bpy.data.libraries.load(str(fp),link=False) as (src,dst):
            name="ASSET__"+asset
            if name not in src.collections: raise ValueError("Missing collection "+name)
            dst.collections=[name]
        col=dst.collections[0]
        sources=[o for o in col.objects if o.type=="MESH" and o.get("surface_role")=="curved_sleeve"]
        if len(sources)!=1: raise ValueError("Invalid source sleeve "+asset)
        mesh=sources[0].data.copy()
        mesh.materials.clear(); mesh.materials.append(target.material_slots[0].material)
        keys=("wrist_profile_revision","arm_profile_revision","profile_ring_segments","profile_outer_ring_count","cuff_above_wrist_mm")
        metadata={key:sources[0][key] for key in keys}
        replacements.append((ar,target,hand,desired,asset,mesh,metadata))
    for ar,target,hand,desired,asset,mesh,metadata in replacements:
        target.data=mesh
        target["asset_id"]=asset
        for key,value in metadata.items(): target[key]=value
        hand.rotation_mode="QUATERNION"; hand.rotation_quaternion=desired
        ar["asset_id"]=asset
        ar["status"]="draft"
    bpy.context.view_layer.update()
    return {"figure":figure_root.name,"replaced":[a for _,_,_,_,a,_,_ in replacements],"figure_count":sum(o.get("figure_age") in {"adult","child"} for o in bpy.context.scene.objects),"note":"Sleeves replaced and neutral wrist orientation aligned; verify the neutral wrist audit and save as a new work version."}
