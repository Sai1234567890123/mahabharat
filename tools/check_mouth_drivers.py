import bpy

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
bpy.ops.wm.open_mainfile(filepath=in_blend)

names = ['KRISHNA_teeth_lower', 'KRISHNA_tongue', 'KRISHNA_mouth_cavity']
for name in names:
    o = bpy.data.objects.get(name)
    if o and o.data.shape_keys and o.data.shape_keys.animation_data:
        drivers = o.data.shape_keys.animation_data.drivers
        print(f"Object {name} has {len(drivers)} drivers:")
        for d in drivers:
            print(f"  Path: {d.data_path}")
            print(f"  Expression: {d.driver.expression}")
            for v in d.driver.variables:
                for t in v.targets:
                    print(f"    Target: {t.id.name if t.id else 'None'} -> {t.data_path}")
    else:
        print(f"Object {name} has NO drivers on shape keys")
