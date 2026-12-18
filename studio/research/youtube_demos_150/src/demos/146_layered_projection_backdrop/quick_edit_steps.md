# Quick Edit round trip (Method 3), Banyan_MainTrunk

1. Edit > Preferences > File Paths > Applications > Image Editor: `C:\Program Files\Krita (x64)\bin\krita.exe`.
2. Select `Banyan_MainTrunk`, Texture Paint mode; in the Shader Editor click the `T_banyan_paint` image node (active).
3. Look through `CAM_S03_brahma_appears` (Numpad 0). Sidebar > Tool > Options > Project Paint > Quick Edit.
   Screen Grab Size is preset to 1920 x 1080 by the script.
4. Krita opens a snapshot. Paste the painted plate on top, align, hide the snapshot layer, save (keep the PNG name).
5. Back in Blender: Apply. The paint lands on the clean `PAINT_UV`, not on a camera UV.
6. Orbit to a side view the S01 push-in reveals, Quick Edit again, paint only the gap. Repeat until no grey shows.
7. Save `T_banyan_paint` (Image > Save As) into `textures/` next to the blend. Do not commit it if over 5 MB (bucket).

Rules from the video: thumbnail the move first; at least three depth layers; group Krita layers by depth so export
is one click; use planes for far things, project-from-view only for ground that the camera does not orbit,
clean-UV Quick Edit for anything the camera travels around. Finish in the compositor with a little Glare and Defocus.
