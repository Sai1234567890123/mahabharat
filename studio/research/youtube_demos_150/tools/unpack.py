import bpy, os
d = r"C:\Users\dharm\MahabharatBuild\youtube_demos\fixtures\tex"; os.makedirs(d, exist_ok=True)
n=0
for im in bpy.data.images:
    if im.packed_file:
        ext = {"PNG":".png","JPEG":".jpg","OPEN_EXR":".exr","TARGA":".tga","HDR":".hdr","WEBP":".webp"}.get(im.file_format, ".png")
        base = bpy.path.clean_name(im.name)
        p = os.path.join(d, base + (ext if not base.lower().endswith(ext) else ""))
        if not os.path.exists(p):
            with open(p, "wb") as f: f.write(im.packed_file.data)
        im.unpack(method="REMOVE") if False else None
        im.packed_files[0] if False else None
        im.filepath = p; im.packed_file and im.unpack(method="USE_ORIGINAL") ; n+=1
print("UNPACKED", n)
bpy.ops.wm.save_mainfile(compress=True)
