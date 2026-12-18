import bpy
t = bpy.data.node_groups.new("p", "CompositorNodeTree")
for ty in ["CompositorNodeNormal","CompositorNodeRLayers","CompositorNodeComposite","CompositorNodeOutputFile","CompositorNodeMixRGB","ShaderNodeMix","CompositorNodeMath","ShaderNodeMath","CompositorNodeMapRange","ShaderNodeMapRange","CompositorNodeValToRGB","ShaderNodeValToRGB","CompositorNodeBlur","CompositorNodeDefocus","CompositorNodeAlphaOver","CompositorNodeViewer","NodeGroupOutput","CompositorNodeSepRGBA","CompositorNodeSeparateColor","ShaderNodeSeparateColor","ShaderNodeVectorMath","CompositorNodeGlare","CompositorNodeZcombine","CompositorNodeSetAlpha","CompositorNodeCurveRGB","CompositorNodeImage"]:
    try:
        n = t.nodes.new(ty); print("PROBE", ty, "IN", [s.name for s in n.inputs], "OUT", [s.name for s in n.outputs])
    except Exception as e: print("PROBE", ty, "NO")
