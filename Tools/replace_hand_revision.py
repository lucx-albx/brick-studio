"""Upgrade only the clamp meshes of one canonical figure on a WORK COPY.
Keeps the wrist stem mesh, all transforms, parent hierarchy, arm meshes and colors.
Run replace_hands(project_root, figure_root) via Blender MCP. No file writes.
"""
from pathlib import Path
import bpy
import json

def replace_hands(project_root, figure_root):
    root_path=Path(project_root).resolve()
    if bpy.context.scene.get("asset_status")=="approved":
        raise RuntimeError("Work on a copy, not an approved master")
    if isinstance(figure_root,str): figure_root=bpy.data.objects.get(figure_root)
    if not figure_root or figure_root.type!="EMPTY" or figure_root.get("figure_age") not in {"adult","child"} or figure_root.name not in bpy.context.scene.objects:
        raise ValueError("Select exactly one canonical adult/child ROOT")
    targets=[]
    for side in ("L","R"):
        hands=[o for o in figure_root.children_recursive if o.get("assembly_role")=="hand."+side]
        if len(hands)!=1: raise ValueError("Expected one hand."+side)
        hand=hands[0]
        if hand.get("asset_id")!="char_hand_c_grip_v001" or not hand.parent or hand.parent.get("asset_id")!=f"char_arm_{side.lower()}_v004":
            raise ValueError("Expected canonical v001 hand and approved-shape v004 arm: "+side)
        if hand.get("status")=="approved": raise ValueError("Work on a draft copy")
        clamps=[o for o in hand.children if o.type=="MESH" and o.get("surface_role")=="clamp"]
        stems=[o for o in hand.children if o.type=="MESH" and o.get("surface_role")=="wrist_stem"]
        if len(clamps)!=1 or len(stems)!=1: raise ValueError("Missing canonical clamp or stem: "+side)
        clamp=clamps[0]; stem=stems[0]
        if clamp.data.shape_keys or len(clamp.material_slots)!=1 or clamp.material_slots[0].material is None:
            raise ValueError("Custom clamp mesh/material")
        if any(abs(s-1)>1e-5 for s in hand.scale) or clamp.location.length>1e-7 or clamp.matrix_basis.to_quaternion().angle>1e-5 or any(abs(s-1)>1e-5 for s in clamp.scale):
            raise ValueError("Custom clamp transforms")
        if len(clamp.data.vertices)!=292 or len(clamp.data.polygons)!=290:
            raise ValueError("Custom clamp topology")
        ys=[v.co.y*1000 for v in clamp.data.vertices]
        if abs(max(ys)-min(ys)-2.2)>0.01 or abs((max(ys)+min(ys))/2+.2)>0.01:
            raise ValueError("Noncanonical v001 grip depth")
        if [m.type for m in clamp.modifiers] != ["BEVEL","WEIGHTED_NORMAL"]:
            raise ValueError("Custom clamp modifiers")
        targets.append((hand,clamp,stem))
    # Validate canonical geometry against the new library normalized along its local Y axis.
    asset="char_hand_c_grip_v002"
    entry=next(a for a in json.loads((root_path/"Assets/CATALOG.json").read_text(encoding="utf-8"))["assets"] if a["id"]==asset and a.get("scope")=="part")
    fp=(root_path/entry["file"]).resolve()
    if not fp.is_relative_to(root_path/"Assets/Parts"):raise ValueError("Invalid technical part path")
    if not fp.is_file(): raise FileNotFoundError(fp)
    with bpy.data.libraries.load(str(fp),link=False) as (src,dst):
        colname="ASSET__"+asset
        if colname not in src.collections: raise ValueError("Missing "+colname)
        dst.collections=[colname]
    col=dst.collections[0]
    source=next(o for o in col.objects if o.type=="MESH" and o.get("surface_role")=="clamp")
    for hand,clamp,stem in targets:
        for a,b in zip(clamp.data.vertices,source.data.vertices):
            q=b.co.copy(); q.y=(q.y+.0002)*2.2/4.0-.0002
            if (a.co-q).length>1e-6: raise ValueError("Custom clamp shape; manual review needed")
    for hand,clamp,stem in targets:
        mat=clamp.material_slots[0].material
        mesh=source.data.copy(); mesh.materials.clear(); mesh.materials.append(mat)
        clamp.data=mesh; clamp["hand_profile_revision"]=2
        for o in (hand,clamp,stem): o["asset_id"]=asset
        hand["status"]="draft"
    bpy.context.view_layer.update()
    return {"figure":figure_root.name,"updated":len(targets),"note":"Only clamps changed; stem meshes, wrist orientation, pivots, colors and all other geometry preserved. Audit neutral pose and save a new work copy."}
