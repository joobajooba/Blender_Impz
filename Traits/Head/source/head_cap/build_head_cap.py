"""Build the "Cap" head trait (sky-blue baseball cap with white chevron logo).
Geometry is reused from the example's MAYC Brim cap (same silhouette in the 2D collection art),
recoloured from red to sky blue, flames dropped, and an embroidered chevron logo added.
Run: blender.exe -b --factory-startup --python build_head_cap.py
Outputs: Traits/Head/head_cap.blend + head_cap.glb (hat only, standalone)
         source/head_cap/: head_cap_basecolor/orm/normal.png, head_cap_on_imp.blend (preview on the rigged imp)
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TRAIT_DIR = os.path.abspath(os.path.join(HERE, "..", ".."))   # Traits/Head
SKY, SHADOW = np.array([0x80, 0xC9, 0xFF]) / 255.0, np.array([0x31, 0x6A, 0x94]) / 255.0   # from the 2D art
BODY_COLOR = "silver"   # display body for the preview file (matches the reference images #118/#155)

bpy.ops.wm.open_mainfile(filepath=os.path.join(REPO, "Rigged", "imp_base_rigged.blend"))
bpy.ops.file.make_paths_absolute()
rig = bpy.data.objects["imp_rig"]
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, "Example Model", "jooba_imp.glb"))
imported = [o for o in bpy.data.objects if o not in before]
src = bpy.data.objects["Mesh002_1"]          # MAYC Brim cap

# ---------- cap object (own mesh, own material, rigid on neck_02) ----------
me = src.data.copy(); me.name = "trait_head_cap"
cap = bpy.data.objects.new("trait_head_cap", me)
bpy.context.scene.collection.objects.link(cap)
cap.matrix_world = src.matrix_world.copy()
# the example's cap mesh also contains the 3D-glasses frame + arms: keep only the cap shells (top above z 0.9)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen, drop = set(), []
for v in bm.verts:
    if v.index in seen: continue
    stack, isl = [v], []
    while stack:
        x = stack.pop()
        if x.index in seen: continue
        seen.add(x.index); isl.append(x); stack.extend(e.other_vert(x) for e in x.link_edges)
    if max(p.co.z for p in isl) < 0.9: drop.extend(isl)
bmesh.ops.delete(bm, geom=drop, context="VERTS")
bm.to_mesh(me); bm.free()
print("REMOVED glasses-frame verts:", len(drop))

# ---------- recoloured base colour texture ----------
src_mat = src.data.materials[0]
def tex_of(mat, socket):
    link = mat.node_tree.nodes["Principled BSDF"].inputs[socket].links[0]
    n = link.from_node
    while n.type != "TEX_IMAGE":
        n = next(i for i in n.inputs if i.is_linked).links[0].from_node
    return n.image
base_img = tex_of(src_mat, "Base Color")
orm_img = tex_of(src_mat, "Metallic")
nrm_img = tex_of(src_mat, "Normal")
W, H = base_img.size
px = np.array(base_img.pixels[:], dtype=np.float32).reshape(H, W, 4)

# rasterise the cap's UV triangles -> mask
mask = np.zeros((H, W), bool)
uv = me.uv_layers.active.data
me.calc_loop_triangles()
for t in me.loop_triangles:
    p = np.array([[uv[l].uv[0] * W, uv[l].uv[1] * H] for l in t.loops])
    x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
    x0, y0 = max(x0 - 2, 0), max(y0 - 2, 0); x1, y1 = min(x1 + 2, W - 1), min(y1 + 2, H - 1)
    if x1 <= x0 or y1 <= y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    (ax, ay), (bx, by), (cx, cy) = p
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-9: continue
    l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
    l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
    l3 = 1 - l1 - l2
    e = -0.02  # slight dilation to cover edge texels
    mask[y0:y1 + 1, x0:x1 + 1] |= (l1 >= e) & (l2 >= e) & (l3 >= e)
lum = px[..., :3] @ np.array([0.2126, 0.7152, 0.0722])

def box_mean(a, wts, r):
    """Masked box blur (radius r) via summed-area tables."""
    def sat(x):
        s = np.zeros((x.shape[0] + 1, x.shape[1] + 1)); s[1:, 1:] = x.cumsum(0).cumsum(1); return s
    S, C = sat(a * wts), sat(wts)
    y0 = np.clip(np.arange(H) - r, 0, H); y1 = np.clip(np.arange(H) + r + 1, 0, H)
    x0 = np.clip(np.arange(W) - r, 0, W); x1 = np.clip(np.arange(W) + r + 1, 0, W)
    def box(T): return T[y1][:, x1] - T[y0][:, x1] - T[y1][:, x0] + T[y0][:, x0]
    return box(S) / np.maximum(box(C), 1e-6)

# remove the flame scorch marks: texels much darker than their neighbourhood -> neighbourhood value
m = mask.astype(float)
for r in (40, 20):
    local = box_mean(lum, m, r)
    blot = mask & (lum < local * 0.82)
    lum = np.where(blot, local, lum)
    m = (mask & ~blot).astype(float)
ref = np.percentile(lum[mask], 85)                      # lit crown fabric -> SKY
ratio = lum / ref
ratio = 1 + (ratio - 1) * np.where(ratio > 0.55, 0.55, 1.0)   # flatten fabric contrast on the crown (2D art is flat)
k = np.clip(ratio, 0, 1.15)[..., None]
dark = np.clip((lum / ref - 0.35) / 0.65, 0, 1)[..., None]   # shadows lean toward the 2D shadow blue
new = (SKY * k) * dark + (SHADOW * k / max(SHADOW.max(), 1e-3) * 0.55) * (1 - dark)
out = px.copy()
out[mask, :3] = np.clip(new[mask], 0, 1)
out_img = bpy.data.images.new("cap_basecolor", W, H, alpha=True)
out_img.pixels[:] = out.ravel()
out_img.filepath_raw = os.path.join(HERE, "head_cap_basecolor.png"); out_img.file_format = "PNG"; out_img.save()
for img, name in ((orm_img, "head_cap_orm.png"), (nrm_img, "head_cap_normal.png")):
    img.filepath_raw = os.path.join(HERE, name); img.file_format = "PNG"; img.save()
print("MASK texels", int(mask.sum()), "ref lum", round(float(ref), 3))

def pbr_material(name, base_path, orm_path, nrm_path, rough=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    def tex(path, cs, y):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
        n.image.colorspace_settings.name = cs; n.location = (-700, y); return n
    if base_path:
        nt.links.new(tex(base_path, "sRGB", 300).outputs["Color"], b.inputs["Base Color"])
    if orm_path:
        sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.location = (-350, 0)
        nt.links.new(tex(orm_path, "Non-Color", 0).outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"]); nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    if nrm_path:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-350, -300)
        nt.links.new(tex(nrm_path, "Non-Color", -300).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if rough is not None: b.inputs["Roughness"].default_value = rough
    return m

cap_mat = pbr_material("trait_head_cap", os.path.join(HERE, "head_cap_basecolor.png"),
                       os.path.join(HERE, "head_cap_orm.png"), os.path.join(HERE, "head_cap_normal.png"))
me.materials.clear(); me.materials.append(cap_mat)

# ---------- embroidered chevron logo "\ /" on the front panel ----------
def project_front(x, z):
    ok, loc, n, _ = cap.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    return (loc, n) if ok else (None, None)

def stroke(p0, p1, width=0.02, segs=14, lift=0.0012, height=0.0024):
    """Thin raised strip following the cap surface from p0=(x,z) to p1=(x,z)."""
    bm = bmesh.new()
    d = Vector((p1[0] - p0[0], p1[1] - p0[1])); L = d.length; d.normalize()
    side = Vector((-d.y, d.x))
    rows = []
    for i in range(segs + 1):
        t = i / segs
        c = Vector(p0) + (Vector(p1) - Vector(p0)) * t
        w = width * (0.75 + 0.25 * math.sin(math.pi * t))      # slightly tapered ends
        row = []
        for s in (-1, 1):
            q = c + side * (w / 2) * s
            loc, n = project_front(q.x, q.y)
            row.append((bm.verts.new(loc + n * lift), bm.verts.new(loc + n * (lift + height))))
        rows.append(row)
    for i in range(segs):
        (a0, a1), (b0, b1) = rows[i]; (c0, c1), (e0, e1) = rows[i + 1]
        bm.faces.new((a1, b1, e1, c1))       # top
        bm.faces.new((a0, a1, c1, c0))       # side
        bm.faces.new((b1, b0, e0, e1))       # side
    (a0, a1), (b0, b1) = rows[0]; bm.faces.new((a0, b0, b1, a1))
    (a0, a1), (b0, b1) = rows[-1]; bm.faces.new((a1, b1, b0, a0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

logo_bm = bmesh.new()
tmp = bpy.data.meshes.new("tmp")
for p0, p1 in (((-0.088, 0.905), (-0.030, 0.815)), ((0.088, 0.905), (0.030, 0.815))):
    b = stroke(p0, p1); b.to_mesh(tmp); b.free()
    logo_bm.from_mesh(tmp)
bpy.data.meshes.remove(tmp)
logo_me = bpy.data.meshes.new("trait_head_cap_logo"); logo_bm.to_mesh(logo_me); logo_bm.free()
for p in logo_me.polygons: p.use_smooth = True
logo_me.materials.append(pbr_material("trait_head_cap_logo", None, None,
                                      os.path.join(HERE, "head_cap_normal.png"), rough=0.7))
logo_me.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.92, 0.92, 0.93, 1)
logo = bpy.data.objects.new("trait_head_cap_logo", logo_me)
bpy.context.scene.collection.objects.link(logo)
# merge logo into the cap object (one trait object, two materials)
bpy.ops.object.select_all(action="DESELECT")
cap.select_set(True); logo.select_set(True); bpy.context.view_layer.objects.active = cap
bpy.ops.object.join()

# ---------- skin: rigid on neck_02, parented to imp_rig ----------
for vg in list(cap.vertex_groups): cap.vertex_groups.remove(vg)
g = cap.vertex_groups.new(name="neck_02"); g.add(range(len(cap.data.vertices)), 1.0, "REPLACE")
cap.parent = rig
cap.modifiers.new("Armature", "ARMATURE").object = rig

# ---------- clean up imported example ----------
for o in imported:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)

# display body colour
body_tex = rig.children[0] if False else bpy.data.objects["imp_body"].data.materials[0].node_tree.nodes["BASE_COLOR"]
body_tex.image = bpy.data.images.load(os.path.join(REPO, "Body", "textures", f"{BODY_COLOR}_texture.png"), check_existing=True)

# ---------- camera + light for viewing ----------
sc = bpy.context.scene
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
tgt = Vector((0, 0, 0.62)); cam.location = Vector((1.3, -3.0, 1.25))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
sun = bpy.data.objects.new("KeyLight", bpy.data.lights.new("KeyLight", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.7, 1)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = 1080

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "head_cap_on_imp.blend"), relative_remap=True)

# ---------- standalone hat: Traits/Head/head_cap.blend + head_cap.glb ----------
# Hat only, at its worn position (fits the imp at rest), vertex group neck_02 = 1.0, textures packed.
# To wear it: parent to imp_rig and add an Armature modifier (or bone-parent to neck_02).
for o in list(bpy.data.objects):
    if o is not cap: bpy.data.objects.remove(o, do_unlink=True)
cap.parent = None
for m in list(cap.modifiers): cap.modifiers.remove(m)
cap.name = cap.data.name = "head_cap"
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TRAIT_DIR, "head_cap.blend"))
bpy.ops.object.select_all(action="DESELECT"); cap.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(TRAIT_DIR, "head_cap.glb"), use_selection=True, export_format="GLB")
print("CAP verts", len(cap.data.vertices), "tris", sum(len(p.vertices) - 2 for p in cap.data.polygons),
      "mats", [m.name for m in cap.data.materials])
print("DONE")
