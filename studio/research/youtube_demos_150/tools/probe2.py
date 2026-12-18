import bpy
sc=bpy.context.scene; vl=sc.view_layers[0]
for p in ["use_pass_diffuse_color","use_pass_diffuse_direct","use_pass_diffuse_indirect","use_pass_normal","use_pass_ambient_occlusion","use_pass_z","use_pass_mist","use_pass_glossy_color","use_pass_emit","use_pass_shadow"]:
    try: setattr(vl,p,True)
    except Exception as e: print("PROBE no",p)
t=bpy.data.node_groups.new("p","CompositorNodeTree"); n=t.nodes.new("CompositorNodeRLayers"); n.scene=sc
print("PROBE", [s.name for s in n.outputs if s.enabled])
