"""Assemble ONE new figure from individual local PART files; no character template.
CLI: blender -b --factory-startup --python-exit-code 1 --python Tools/assemble_character.py -- --name MyCharacter --age adult [--rig] [--clips Walk Run]
MCP: import assemble_character and call assemble(project_root,name,age).
Use a new scene/process if a previous figure is open; never clear it silently.
"""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from append_asset import append_asset
ROLES={"ROOT":None,"hips":"ROOT","torso":"hips","head":"torso","arm.L":"torso","hand.L":"arm.L","arm.R":"torso","hand.R":"arm.R","leg.L":"hips","leg.R":"hips"}

def save_checkpoint(project_root,name,stage="base"):
    root=Path(project_root).resolve()
    for part in (name,stage):
        if not part or any(c in part for c in "/\\:") or part in {".",".."}:raise ValueError("Invalid checkpoint name")
    dest=root/"Work/Generated"/name;dest.mkdir(parents=True,exist_ok=True)
    file=dest/(name+"_"+stage+".blend")
    if file.exists():raise FileExistsError(file)
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
    if not file.is_file() or file.stat().st_size==0:raise RuntimeError("Checkpoint save failed")
    print("CHECKPOINT_SAVED",file,file.stat().st_size,"bytes")
    return file

def assemble(project_root,name,age="adult",*,checkpoint=True):
    root=Path(project_root).resolve()
    if age not in {"adult","child"}:raise ValueError("Select exactly one age")
    if not name or any(c in name for c in "/\\:") or name in {".",".."}:raise ValueError("Invalid name")
    if checkpoint and (root/"Work/Generated"/name/(name+"_base.blend")).exists():raise FileExistsError("Checkpoint already exists; choose new task name")
    scene=bpy.context.scene
    if any(o.type in {"MESH","ARMATURE"} or o.get("figure_age") for o in scene.objects):raise ValueError("Scene already contains geometry/character; open a new dedicated scene, do not erase it")
    cat=json.loads((root/"Assets/CATALOG.json").read_text(encoding="utf-8"))
    s=json.loads((root/"Standards/geometry.json").read_text(encoding="utf-8"));f=s["figure"];mm=s["units"]["mm_to_blender_units"]
    default=cat["default_parts"]
    scene.unit_settings.system="METRIC";scene.unit_settings.scale_length=1;scene.unit_settings.length_unit="MILLIMETERS"
    scene.render.fps=24;scene.render.fps_base=1
    col=bpy.data.collections.new("FIGURE__"+name);scene.collection.children.link(col)
    p={};mats={}
    def new_empty():
        o=bpy.data.objects.new(age+"/ROOT",None);col.objects.link(o);o["figure_age"]=age;o.empty_display_size=.001;return o
    p["ROOT"]=new_empty()
    def part(role,asset_kind,offset,axis=None):
        src=append_asset(root,default[asset_kind],allow_draft=True,parent_collection=col)
        objs=list(src.all_objects);pivot=next(o for o in objs if o.parent is None)
        for o in objs:
            col.objects.link(o)
            for c in list(o.users_collection):
                if c!=col:c.objects.unlink(o)
        bpy.data.collections.remove(src)
        pivot.name=age+"/"+role;pivot["assembly_role"]=role;pivot.parent=p[ROLES[role]]
        pivot.matrix_parent_inverse=Matrix.Identity(4);pivot.location=Vector(offset)*mm
        if axis is not None:
            pivot.rotation_mode="QUATERNION";pivot.rotation_quaternion=Vector((0,0,1)).rotation_difference(Vector(axis).normalized())
        for o in objs:
            if o.type=="MESH":
                o.name=pivot.name+"__"+o["surface_role"];o.data=o.data.copy()
                for slot in o.material_slots:
                    m=slot.material
                    if m:
                        base,sep,suffix=m.name.rpartition(".");key=base if sep and suffix.isdigit() else m.name
                        if key not in mats:mats[key]=m.copy()
                        slot.material=mats[key]
        p[role]=pivot
    h=f["hips"];t=f["torso"];a=f["arm"];l=f["legs"];head=f["head"]
    part("hips","hips",(0,0,l[age+"_axle_height"]+h["axle_to_belt_bottom"]))
    part("torso","torso",(0,0,h["height"]))
    part("head","head",(0,0,t["height"]+head["collar_height"]))
    for side,sign in (("L",1),("R",-1)):
        part("arm."+side,"arm."+side,(sign*t["shoulder_x"],0,t["shoulder_z"]))
        w=a["wrist_from_shoulder_left"];axis=list(a["elbow_profile"]["stem_axis_left"]);axis[0]*=sign
        part("hand."+side,"hand",(sign*w[0],w[1],w[2]),axis)
        part("leg."+side,"leg."+age,(sign*h["leg_x"],0,-h["axle_to_belt_bottom"]))
    bpy.context.view_layer.update()
    scene["requested_age"]=age;scene["requested_figure_count"]=1;scene["asset_status"]="draft"
    scene["standard"]=s["standard"]
    # Set viewport sensible for millimetre models, and select the single model.
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=="VIEW_3D":
                sp=area.spaces.active;sp.clip_start=.0001;sp.clip_end=100
                sp.shading.color_type="MATERIAL";sp.region_3d.view_distance=.10;sp.region_3d.view_location=Vector((0,0,.020 if age=="adult" else .0178))
                sp.region_3d.view_rotation=Vector((.45,-1,.28)).to_track_quat("Z","Y")
    bpy.context.view_layer.objects.active=p["ROOT"];p["ROOT"].select_set(True)
    if checkpoint:save_checkpoint(root,name,"base")
    return col,p

def bind_adult(project_root,col,p):
    root=Path(project_root).resolve();spec=json.loads((root/"Assets/Rigs/Universal_v001/RigSpec.json").read_text(encoding="utf-8"))
    if p["ROOT"].get("figure_age")!="adult":raise ValueError("Child rig is not certified")
    bpy.context.view_layer.update()
    for role in ROLES:
        if max(abs(p[role].matrix_world[i][j]-spec["rest_matrices"][role][i][j]) for i in range(4) for j in range(4))>1e-6:
            raise ValueError("Neutral pivot does not match rig: "+role)
    src=append_asset(root,spec["rig_id"],allow_draft=True,parent_collection=col)
    arm=next(o for o in src.all_objects if o.type=="ARMATURE")
    col.objects.link(arm);src.objects.unlink(arm);bpy.data.collections.remove(src)
    # Bind local mesh copies, including any previously created decorations on the pivot hierarchy.
    mesh_objs=[o for o in col.all_objects if o.type=="MESH"]
    for o in mesh_objs:
        ancestor=o.parent
        while ancestor and ancestor not in p.values():ancestor=ancestor.parent
        if ancestor is None or o.vertex_groups or any(m.type=="ARMATURE" for m in o.modifiers):raise ValueError("Unexpected mesh binding: "+o.name)
        role=next(r for r,v in p.items() if v==ancestor)
        world=o.matrix_world.copy();o.parent=arm;o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_world=world
        vg=o.vertex_groups.new(name=role);vg.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
        mod=o.modifiers.new("Rigid joint","ARMATURE");mod.object=arm;mod.use_vertex_groups=True;mod.use_bone_envelopes=False
    for o in p.values():bpy.data.objects.remove(o,do_unlink=True)
    arm["figure_age"]="adult";bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.context.view_layer.update()
    return arm

def main():
    if not bpy.app.background:raise RuntimeError("New Blender background process required")
    root=Path(__file__).resolve().parents[1]
    ap=argparse.ArgumentParser();ap.add_argument("--name",required=True);ap.add_argument("--age",choices=["adult","child"],default="adult");ap.add_argument("--rig",action="store_true");ap.add_argument("--clips",nargs="*",choices=["Walk","Run"],default=[])
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not args.name or any(c in args.name for c in '/\\:') or args.name in {".",".."}:raise ValueError("Invalid name")
    if args.clips and not args.rig:raise ValueError("Use --rig with clips")
    if args.rig and args.age!="adult":raise ValueError("Child rig not available")
    dest=root/"Work/Generated"/args.name
    if dest.exists():raise FileExistsError(dest)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col,p=assemble(root,args.name,args.age)
    if args.rig:
        arm=bind_adult(root,col,p)
        if args.clips:
            from apply_rig_action import apply_rig_action
            for clip in args.clips:apply_rig_action(root,arm,clip,activate=False)
            apply_rig_action(root,arm,args.clips[0],set_timeline=True)
    file=dest/(args.name+".blend")
    if file.exists():raise FileExistsError(file)
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
    if not file.is_file() or file.stat().st_size==0:raise RuntimeError("Save failed")
    print("CHARACTER_SAVED",file,file.stat().st_size,"bytes")
if __name__=="__main__":main()
