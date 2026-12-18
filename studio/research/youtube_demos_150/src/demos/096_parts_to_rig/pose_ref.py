"""Study 096 demo: 'Save pose ref' button for agent feedback (Blender 5.x, run from the Text Editor).
Writes pose_refs/<action>_<frame>.json next to the .blend: {bone: [w, x, y, z] quaternion, loc: [...]}.
Tell Claude 'match pose_refs/<file>.json on frame N' instead of describing the pose in words."""
import bpy, json, os

class D096_OT_save_pose(bpy.types.Operator):
    bl_idname = "d096.save_pose_ref"
    bl_label = "Save pose ref"
    def execute(self, ctx):
        arm = ctx.active_object
        if not arm or arm.type != "ARMATURE":
            self.report({"ERROR"}, "Select an armature"); return {"CANCELLED"}
        act = arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else "noaction"
        f = ctx.scene.frame_current
        data = {"armature": arm.name, "action": act, "frame": f, "bones": {}}
        for pb in arm.pose.bones:
            q = pb.matrix_basis.to_quaternion()
            data["bones"][pb.name] = {"rot": [round(v, 5) for v in q], "loc": [round(v, 5) for v in pb.location]}
        folder = os.path.join(bpy.path.abspath("//"), "pose_refs"); os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"{act}_{f:04d}.json")
        with open(path, "w") as fh:
            json.dump(data, fh, indent=1)
        self.report({"INFO"}, path); return {"FINISHED"}

class D096_OT_apply_pose(bpy.types.Operator):
    bl_idname = "d096.apply_pose_ref"
    bl_label = "Apply pose ref"
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    def invoke(self, ctx, ev):
        ctx.window_manager.fileselect_add(self); return {"RUNNING_MODAL"}
    def execute(self, ctx):
        arm = ctx.active_object
        data = json.load(open(self.filepath))
        for name, v in data["bones"].items():
            pb = arm.pose.bones.get(name)
            if pb:
                pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = v["rot"]; pb.location = v["loc"]
                pb.keyframe_insert("rotation_quaternion"); pb.keyframe_insert("location")
        return {"FINISHED"}

class D096_PT_panel(bpy.types.Panel):
    bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "D096"; bl_label = "Pose refs"
    def draw(self, ctx):
        self.layout.operator("d096.save_pose_ref"); self.layout.operator("d096.apply_pose_ref")

for c in (D096_OT_save_pose, D096_OT_apply_pose, D096_PT_panel):
    bpy.utils.register_class(c)
