"""Generate ONLY the empty adult skeleton from the approved RigSpec rest matrices.
Run dedicated Blender background process; refuses overwrite, no meshes/actions.
"""
from pathlib import Path
import json,bpy
from mathutils import Matrix

def main():
    if not bpy.app.background:raise RuntimeError("Run as a new Blender process")
    root=Path(__file__).resolve().parents[1]
    folder=root/"Assets/Rigs/Universal_v001";out=folder/"Skeleton.blend"
    if out.exists():raise FileExistsError(out)
    spec=json.loads((folder/"RigSpec.json").read_text(encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system="METRIC";s.unit_settings.scale_length=1;s.unit_settings.length_unit="MILLIMETERS"
    col=bpy.data.collections.new("RIG__BrickStudio_Adult_v001");s.collection.children.link(col)
    data=bpy.data.armatures.new("BrickStudio_Adult_Skeleton_v001")
    arm=bpy.data.objects.new("RIG_Adult_v001",data);col.objects.link(arm)
    arm["rig_id"]=spec["rig_id"];arm["rig_contract"]="BrickStudio-rigid-v001";arm.show_in_front=True
    arm.select_set(True);bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode="EDIT")
    for role in spec["rig_bones"]:
        b=data.edit_bones.new(role);b.length=.003;b.matrix=Matrix(spec["rest_matrices"][role]);b.length=.003
        parent=spec["parents"][role]
        if parent:b.parent=data.edit_bones[parent]
        b.use_connect=False;b.use_deform=True
    bpy.ops.object.mode_set(mode="OBJECT")
    errors=[]
    for role in spec["rig_bones"]:
        b=data.bones[role];expected=spec["rest_matrices"][role]
        errors.append(max(abs(b.matrix_local[i][j]-expected[i][j]) for i in range(4) for j in range(4)))
        assert (b.parent.name if b.parent else None)==spec["parents"][role]
        arm.pose.bones[role].rotation_mode="QUATERNION"
    if max(errors)>1e-6 or len(s.objects)!=1 or len(bpy.data.actions):raise RuntimeError("Skeleton validation failed")
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print("SKELETON_OK",len(data.bones),"bones, meshes=0, actions=0, max_rest_matrix_error=",max(errors))
if __name__=="__main__":main()
