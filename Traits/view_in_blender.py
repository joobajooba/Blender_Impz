# Run: blender.exe <trait>_on_imp.blend --python view_in_blender.py
# Shows the scene in Material Preview through the file's camera, without overlays.
import bpy

def setup():
    win = bpy.context.window_manager.windows[0]
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.type = "MATERIAL"
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = "CAMERA"
            region = next(r for r in area.regions if r.type == "WINDOW")
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.view3d.view_center_camera()
    return None

bpy.app.timers.register(setup, first_interval=1.5)
