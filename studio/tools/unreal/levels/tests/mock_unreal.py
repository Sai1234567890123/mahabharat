"""Stand-in for Unreal's `unreal` module, enough to run ue_build_levels.py outside the editor.

It records imports, levels, actors and instances so tests can check counts and transforms. It does not check
that Unreal accepts every property name; those were taken from the UE Python API and the repo's working scripts.
"""
import math
import types

STATE = {"assets": {}, "imports": [], "levels": [], "actors": [], "current_level": None, "warnings": [], "errors": []}


class Obj:
    """Accepts any attribute or call; records editor properties."""

    def __init__(self, kind="obj", **kw):
        self._kind = kind
        self._props = dict(kw)

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return Obj(f"{self._kind}.{name}")

    def __call__(self, *a, **kw):
        return Obj(f"{self._kind}()")

    def set_editor_property(self, k, v):
        self._props[k] = v

    def get_editor_property(self, k):
        return self._props.setdefault(k, Obj(k))

    def is_empty(self):
        return True


class Vector:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)


class Rotator:
    def __init__(self, roll=0.0, pitch=0.0, yaw=0.0):
        self.roll, self.pitch, self.yaw = float(roll), float(pitch), float(yaw)


class Quat:
    def __init__(self, r):
        self.r = r

    def rotator(self):
        return self.r


class Transform:
    def __init__(self, location=None, rotation=None, scale=None):
        self.translation = location or Vector()
        self.rotation = Quat(rotation or Rotator())
        self.scale3d = scale or Vector(1, 1, 1)


class LinearColor:
    def __init__(self, r=0, g=0, b=0, a=1):
        self.rgba = (r, g, b, a)


class Color(LinearColor):
    pass


class StaticMesh(Obj):
    def __init__(self, path):
        super().__init__("StaticMesh")
        self.path = path
        self.static_materials = [types.SimpleNamespace(material_slot_name="MAT_Sandstone")]
        self._props["nanite_settings"] = types.SimpleNamespace(enabled=False)
        self._props["body_setup"] = Obj("BodySetup")

    def set_material(self, i, m):
        self._props[f"mat{i}"] = m


class Asset(Obj):
    pass


def _register(path, obj):
    STATE["assets"][path] = obj
    return obj


class EditorAssetLibrary:
    @staticmethod
    def does_asset_exist(p):
        return p in STATE["assets"]

    @staticmethod
    def load_asset(p):
        return STATE["assets"].get(p)

    @staticmethod
    def save_loaded_asset(a):
        return True

    @staticmethod
    def list_assets(*a, **k):
        return list(STATE["assets"])


class _AssetTools:
    def import_asset_tasks(self, tasks):
        for t in tasks:
            name = t.destination_name or t.filename.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
            path = f"{t.destination_path}/{name}"
            STATE["imports"].append((t.filename, path))
            _register(path, StaticMesh(path) if t.filename.lower().endswith(".fbx") else Asset("Texture2D"))

    def create_asset(self, name, folder, cls, factory):
        return _register(f"{folder}/{name}", Asset(getattr(cls, "__name__", "asset")))


class AssetToolsHelpers:
    @staticmethod
    def get_asset_tools():
        return _AssetTools()


class AssetImportTask:
    def __init__(self):
        self.filename = ""
        self.destination_path = ""
        self.destination_name = ""
        self.automated = self.replace_existing = self.save = False
        self.options = None


class FbxImportUI(Obj):
    def __init__(self):
        super().__init__("FbxImportUI")
        self.static_mesh_import_data = Obj("smd")


class Actor(Obj):
    pass


class Component(Obj):
    def __init__(self, kind):
        super().__init__(kind)
        self.instances = []
        self.mesh = None

    def set_static_mesh(self, m):
        self.mesh = m

    def add_instances(self, ts, world_space):
        self.instances.extend(ts)

    def set_light_color(self, c):
        pass


class SpawnedActor(Obj):
    def __init__(self, kind, loc=None, rot=None, mesh=None):
        super().__init__(kind)
        self.label = ""
        self.folder = ""
        self.loc, self.rot, self.mesh = loc, rot, mesh
        self.scale = None
        self.comps = []

    def set_actor_label(self, l):
        self.label = l

    def get_actor_label(self):
        return self.label

    def set_folder_path(self, f):
        self.folder = f

    def set_actor_scale3d(self, s):
        self.scale = s

    def get_component_by_class(self, cls):
        return Component(getattr(cls, "__name__", "comp"))

    def get_cine_camera_component(self):
        return Component("cine")


class _ActorSub:
    def spawn_actor_from_class(self, cls, loc, rot=None):
        a = SpawnedActor(getattr(cls, "__name__", "actor"), loc, rot)
        a.level = STATE["current_level"]
        STATE["actors"].append(a)
        return a

    def spawn_actor_from_object(self, obj, loc, rot=None):
        a = SpawnedActor("StaticMeshActor", loc, rot, obj)
        a.level = STATE["current_level"]
        STATE["actors"].append(a)
        return a

    def get_all_level_actors(self):
        return [a for a in STATE["actors"] if a.level == STATE["current_level"]]

    def destroy_actor(self, a):
        STATE["actors"].remove(a)


class _LevelSub:
    def new_level(self, p):
        STATE["levels"].append(p)
        STATE["assets"][p] = Asset("World")
        STATE["current_level"] = p
        return True

    def load_level(self, p):
        STATE["current_level"] = p
        return True

    def save_current_level(self):
        return True


class _SDS:
    def k2_gather_subobject_data_for_instance(self, actor):
        return [actor]

    def add_new_subobject(self, params):
        comp = Component("ISM")
        params.parent_handle.comps.append(comp)
        return comp, Obj("fail")


class SubobjectDataBlueprintFunctionLibrary:
    @staticmethod
    def get_data(h):
        return h

    @staticmethod
    def get_associated_object(d):
        return d


class AddNewSubobjectParams:
    def __init__(self, parent_handle=None, new_class=None, blueprint_context=None):
        self.parent_handle = parent_handle
        self.new_class = new_class


_SUBS = {"EditorActorSubsystem": _ActorSub(), "LevelEditorSubsystem": _LevelSub()}


class EditorActorSubsystem: pass
class LevelEditorSubsystem: pass
class SubobjectDataSubsystem: pass
class InstancedStaticMeshComponent: pass
class DirectionalLight: pass
class DirectionalLightComponent: pass
class SkyAtmosphere: pass
class SkyLight: pass
class SkyLightComponent: pass
class ExponentialHeightFog: pass
class ExponentialHeightFogComponent: pass
class CineCameraActor: pass
class TextRenderActor: pass
class TextRenderComponent: pass
class Material: pass
class MaterialInstanceConstant: pass
class MaterialFactoryNew: pass
class MaterialInstanceConstantFactoryNew: pass
class MaterialExpressionConstant3Vector: pass
class MaterialExpressionConstant: pass
class MaterialExpressionTextureSampleParameter2D: pass


def get_editor_subsystem(cls):
    return _SUBS[cls.__name__]


def get_engine_subsystem(cls):
    return _SDS()


class ScopedSlowTask:
    def __init__(self, *a):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def make_dialog(self, *a):
        pass

    def enter_progress_frame(self, *a):
        pass


class EditorLoadingAndSavingUtils:
    @staticmethod
    def save_dirty_packages(*a):
        return True


MaterialEditingLibrary = Obj("MEL")
MaterialProperty = Obj("MaterialProperty")
MaterialSamplerType = Obj("MaterialSamplerType")
TextureCompressionSettings = Obj("TCS")
CollisionTraceFlag = Obj("CollisionTraceFlag")
FBXImportType = Obj("FBXImportType")


def log(m):
    pass


def log_warning(m):
    STATE["warnings"].append(m)


def log_error(m):
    STATE["errors"].append(m)
