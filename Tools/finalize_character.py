"""Save and reopen a standalone personal character, optionally loading existing Actions.
Use a SEPARATE Blender process. No catalog writes. No source overwrite.
blender -b --python-exit-code 1 --python Tools/finalize_character.py -- --input "Work/Input/model.blend" --output "Assets/Characters/Adult/MyName/MyName.blend" --clips Walk Run --active Walk
Use --verify-only with --input to check an existing file without writing it.
"""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_rig_action import apply_rig_action

def inspect():
    scene=bpy.context.scene
    rigs=[o for o in scene.objects if o.type=="ARMATURE"]
    roots=[o for o in scene.objects if o.type=="EMPTY" and o.get("figure_age") in {"adult","child"}]
    if len(rigs)+len(roots)!=1:raise RuntimeError("Expected exactly ONE personal character")
    actor=(rigs+roots)[0];meshes=[o for o in scene.objects if o.type=="MESH"]
    if not meshes:raise RuntimeError("No character meshes in scene")
    if any(o not in actor.children_recursive for o in meshes):raise RuntimeError("Other meshes outside the selected character; isolate the actor")
    # An Append can leave a Library datablock/weak origin reference even though all IDs are local.
    linked=[f"{id.bl_rna.identifier}:{id.name}" for id in bpy.data.user_map() if getattr(id,"library",None) is not None]
    if linked:raise RuntimeError("Actual linked datablocks remain: "+", ".join(linked[:10]))
    if any(o.library or o.data.library for o in meshes):raise RuntimeError("External linked mesh/object")
    if rigs:
        for o in meshes:
            mods=[m for m in o.modifiers if m.type=="ARMATURE" and m.object==actor]
            if len(mods)!=1 or len(o.vertex_groups)!=1 or o.vertex_groups[0].name not in actor.data.bones or any(len(v.groups)!=1 or abs(v.groups[0].weight-1)>1e-5 for v in o.data.vertices):
                raise RuntimeError("Non-rigid or unbound mesh: "+o.name)
    return actor,meshes,{"character_count":1,"actor":actor.name,"mesh_count":len(meshes),"bone_count":len(actor.data.bones) if rigs else 0,"actions":[a.name for a in bpy.data.actions],"active_action":actor.animation_data.action.name if actor.animation_data and actor.animation_data.action else None}

def assert_images_local():
    for im in bpy.data.images:
        if im.source in {"FILE","TILED","SEQUENCE","MOVIE"} and im.users and not im.packed_file and not (hasattr(im,"packed_files") and len(im.packed_files)):
            raise RuntimeError("Unpacked external image: "+im.name)

def set_view(actor,meshes):
    for o in [actor,*meshes]:
        o.hide_set(False);o.hide_viewport=False
    def reveal(layer):
        if any(o.name in layer.collection.all_objects for o in [actor,*meshes]):
            layer.exclude=False;layer.hide_viewport=False;layer.collection.hide_viewport=False
        for c in layer.children:reveal(c)
    reveal(bpy.context.view_layer.layer_collection)
    bpy.ops.object.select_all(action="DESELECT");actor.select_set(True);bpy.context.view_layer.objects.active=actor
    bpy.context.view_layer.update()
    coords=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    target=Vector(tuple((max(c[i] for c in coords)+min(c[i] for c in coords))/2 for i in range(3)))
    extent=max(max(c[i] for c in coords)-min(c[i] for c in coords) for i in range(3))
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=="VIEW_3D":
                sp=area.spaces.active;sp.clip_start=.0001;sp.clip_end=100
                sp.shading.type="SOLID";sp.shading.color_type="MATERIAL";sp.region_3d.view_distance=max(.06,extent*2.7);sp.region_3d.view_location=target
                sp.region_3d.view_rotation=Vector((.45,-1,.28)).to_track_quat("Z","Y")

def main():
    if not bpy.app.background:raise RuntimeError("Run as a separate background process")
    root=Path(__file__).resolve().parents[1]
    ap=argparse.ArgumentParser();ap.add_argument("--input",required=True);ap.add_argument("--output");ap.add_argument("--verify-only",action="store_true");ap.add_argument("--clips",nargs="*",choices=["Walk","Run"],default=[]);ap.add_argument("--active",choices=["Walk","Run"])
    a=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    src=(root/a.input).resolve()
    if not src.is_file() or src.suffix.lower()!=".blend":raise FileNotFoundError(src)
    if a.verify_only and (a.output or a.clips):raise ValueError("Verify-only does not save or change Actions")
    if not a.verify_only:
        if not a.output:raise ValueError("Required --output")
        out=(root/a.output).resolve()
        if out==src or out.exists() or out.suffix.lower()!=".blend":raise ValueError("Output must be a NEW .blend")
        if any(out.is_relative_to(root/"Assets"/d) for d in ("Parts","Rigs","Animations")) or out.is_relative_to(root/"Archive"):
            raise ValueError("Personal file must be outside technical/archived library")
    bpy.ops.wm.open_mainfile(filepath=str(src))
    actor,meshes,before=inspect()
    print("SOURCE_OK",json.dumps(before))
    if a.verify_only:
        assert_images_local();return
    if a.clips:
        if actor.type!="ARMATURE":raise RuntimeError("Compatible rig required before applying Actions")
        for clip in a.clips:apply_rig_action(root,actor,clip,activate=False)
        active=a.active or a.clips[0]
        if active not in a.clips:raise ValueError("Active must be one of requested clips")
        apply_rig_action(root,actor,active,set_timeline=True)
    for ac in bpy.data.actions:ac.use_fake_user=True
    bpy.ops.file.pack_all();assert_images_local()
    set_view(actor,meshes)
    expected=inspect()[2]
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    if not out.is_file() or out.stat().st_size==0:raise RuntimeError("Not saved")
    bpy.ops.wm.open_mainfile(filepath=str(out))
    actual=inspect()[2];assert_images_local()
    if actual!=expected:raise RuntimeError("Reopened file not identical to expected inventory")
    print("FINAL_REOPEN_OK",str(out),"bytes",out.stat().st_size,json.dumps(actual))
if __name__=="__main__":main()
