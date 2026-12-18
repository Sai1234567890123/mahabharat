"""MB Picker: a body-shaped bone picker for our Rigify hero rigs (study 123). Blender 5.x.
Run inside Blender (Scripting > Run Script) to get the N-panel tab, or headless with `-- --check` to verify bone names."""
import bpy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else ""
LAYOUT_FILE = os.path.join(HERE, "picker_layout.json")
LAYOUT = json.load(open(LAYOUT_FILE))["rows"] if os.path.exists(LAYOUT_FILE) else [[["Root", ["root"]]]]
BUTTONS = {label: bones for row in LAYOUT for label, bones in row}


def active_rig(ctx):
    ob = ctx.object
    return ob if ob and ob.type == "ARMATURE" else None


def saved_sets(rig):
    return json.loads(rig.get("mb_picker_sets", "{}"))   # user sets travel inside the .blend


class MBP_OT_select(bpy.types.Operator):
    bl_idname = "mbp.select"; bl_label = "Pick"; bl_options = {"REGISTER", "UNDO"}
    label: bpy.props.StringProperty()

    def invoke(self, ctx, event):
        rig = active_rig(ctx)
        if not rig:
            return {"CANCELLED"}
        bones = BUTTONS.get(self.label) or saved_sets(rig).get(self.label, [])
        if not event.shift:                                   # Shift-click adds to the selection
            for b in rig.pose.bones:                         # 5.x: selection lives on pose bones
                b.select = False
        for name in bones:
            b = rig.pose.bones.get(name)
            if b:
                b.select = True; rig.data.bones.active = b.bone
        return {"FINISHED"}


class MBP_OT_key(bpy.types.Operator):
    bl_idname = "mbp.key"; bl_label = "Key selected"; bl_options = {"REGISTER", "UNDO"}

    def execute(self, ctx):
        f = ctx.scene.frame_current
        for pb in ctx.selected_pose_bones or []:
            for path in ("location", "rotation_quaternion", "rotation_euler", "scale"):
                pb.keyframe_insert(path, frame=f)
        return {"FINISHED"}


class MBP_OT_save(bpy.types.Operator):
    bl_idname = "mbp.save"; bl_label = "Save set"; bl_options = {"REGISTER", "UNDO"}
    name: bpy.props.StringProperty(name="Name", default="Set")

    def invoke(self, ctx, event):
        return ctx.window_manager.invoke_props_dialog(self)

    def execute(self, ctx):
        rig = active_rig(ctx); sets = saved_sets(rig)
        sets[self.name] = [b.name for b in rig.pose.bones if b.select]
        rig["mb_picker_sets"] = json.dumps(sets)
        return {"FINISHED"}


class MBP_PT_panel(bpy.types.Panel):
    bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "MB Picker"; bl_label = "Hero picker"

    @classmethod
    def poll(cls, ctx):
        return active_rig(ctx) is not None

    def draw(self, ctx):
        col = self.layout.column(align=True)
        for row in LAYOUT:                                    # body-shaped grid, as in the video
            r = col.row(align=True)
            for label, _ in row:
                r.operator("mbp.select", text=label).label = label
        sets = saved_sets(active_rig(ctx))
        if sets:
            col.separator(); col.label(text="Saved sets")
            for label in sets:
                col.operator("mbp.select", text=label).label = label
        col.separator()
        r = col.row(align=True); r.operator("mbp.key"); r.operator("mbp.save")


CLASSES = (MBP_OT_select, MBP_OT_key, MBP_OT_save, MBP_PT_panel)


def check():
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    for rig in rigs:
        print("RIG", rig.name)
        for label, bones in BUTTONS.items():
            miss = [b for b in bones if b not in rig.data.bones]
            print(("OK  " if not miss else "MISSING ") + label + ("" if not miss else " " + ", ".join(miss)))


if "--check" in sys.argv:
    check()
else:
    for c in CLASSES:
        try:
            bpy.utils.unregister_class(c)
        except RuntimeError:
            pass
        bpy.utils.register_class(c)
    print("MB Picker registered: Pose Mode > N panel > MB Picker")
