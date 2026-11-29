# IMPZ 3D Model Spec (for Claude)

Source of truth for generating new Impz traits and posing Impz in Blender. Measured in Blender 5.2.1 from repo files (2026-11-29). All numbers are metres in Blender world space unless noted. Read §0 first; jump to sections as needed.

## 0. Quick facts
- **Character**: chibi imp/devil. Huge round head (~58% of height), pointed ears, cream bull-horns, angry half-lidded eyes, tiny frown, stubby mitten arms (3 fingers + thumb), short legs, thin tail with a spade tip.
- **Height**: 1.155 total (feet −0.030 → horn tips 1.125); 1.011 without horns. Origin at (0, 0, 0) between the feet.
- **Axes**: faces **−Y**, **+X = character's left** (`_l` bones), +Z up. Unit scale 1.0, metric.
- **Body mesh**: 1 object `model`, 11,557 verts, 20,950 tris (all triangles), 30 UV/mesh islands, 1 material, 1 UV map, smooth shading with custom normals.
- **Body variants** (8 FBXs: blue, cyan, green, khaki, pink, purple, red, silver) have **identical geometry** (md5 `a4cf8b23…`). Only the base-colour texture differs. The textures `diamond_texture.png` and `gold_texture.png` exist in Downloads but have no FBX.
- **Rig**: only in `Example Model/jooba_imp.glb`. 89 bones, **UE5 Mannequin naming** (`pelvis`, `spine_01…05`, `neck_01/02`, `head`, `clavicle_l`, `upperarm_twist_01_l` …). Body FBXs are **not rigged**. A ready rigged body is in **`Rigged/imp_base_rigged.blend`**.
- **Shading**: PBR Principled BSDF, 1000×1000 textures, base colour + packed ORM (R=AO, G=roughness, B=metallic) + tangent normal map. Matte soft-vinyl / clay-toy look (roughness ≈0.57, metallic 0).

## 1. Files
| Path | Content | Notes |
|---|---|---|
| **`Rigged/imp_base_rigged.blend`** | **Start here for posing or traits.** Body (`imp_body`) skinned to the 89-bone rig (`imp_rig`), with a clean material `imp_body` (nodes `BASE_COLOR`, `ORM`, `NORMAL`). | Texture paths are relative to `Body/textures/`. To recolour, point the image in node `BASE_COLOR` at another `<color>_texture.png`. |
| `Body/<color>_imp.fbx` ×8 | Unrigged body, mesh `model`, material `mat` | Textures are **not embedded**: paths point to the author's Downloads folder (or a non-existent `Body\`), and the normal map `Image_2` is missing. Relink them to `Body/textures/` (§9.1). |
| `Body/textures/` | `<color>_texture.png` ×10 (blue, cyan, diamond, gold, green, khaki, pink, purple, red, silver; 1000², sRGB, alpha = 1), `body_normal.png`, `body_orm.png` (Non-Color) | Normal and ORM maps were extracted from jooba_imp.glb (`Image_2`, `Image_0`). They are shared by every colour. Gold and diamond have textures but no FBX. |
| `Example Model/jooba_imp.glb` | Rigged imp + traits (cap, fire, 3D glasses, armour vest, checkered shorts). Textures embedded. | Armature object is named `Scene`. Contains a stray unparented `Icosphere` (r = 1 m, no material); ignore or delete it. |
| `docs/renders/` | 700² reference PNGs: body front/three-quarter/side/back/head, jooba front/three-quarter, pose test | Look at only the 1–2 renders you need (each image costs tokens). |

## 2. Anatomy & proportions
The body mesh is made of separate shells (islands). They overlap and intersect rather than being welded, and most are mirrored L/R pairs.

| Part | Islands (verts each) | Bounds (x / y / z) | Notes |
|---|---|---|---|
| Head | 2 halves (1023) split at x=0 | x ±0.265, y −0.279…0.278, z 0.396…0.981 | Near-sphere 0.53 W × 0.56 D × 0.585 H. Subtle V-shaped "widow's peak" brow ridge and a small nose bump. |
| Eyes | 753 + 433 + 107 per eye | centres x ±0.09, z ≈0.62, front y ≈ −0.247 | Large almond eyes. Off-white sclera, **violet/purple iris**, dark pupil, dark lash line, heavy skin-coloured **upper lids slanted down toward the nose (angry/grumpy)**. Eye colours are the same in every variant. |
| Mouth | (texture + normal map) | z ≈0.53 | Tiny downturned frown, no lips or teeth. |
| Ears | 182 + 152 per ear | x ±0.25…0.435, z 0.574…0.807 | Large pointed elf/bat ears sticking out sideways, tips slightly up, inner cup visible. They are the widest point of the model (0.87). |
| Horns | 284 + 178 per horn | x ±0.139…0.383, z 0.762…1.125, y −0.168…−0.009 | Cream/bone crescent (bull-style) horns. They rise from the upper-front of the skull, sweep outward, then curve up and slightly in. Darker tan near the base. |
| Neck | 81 (cap) | z 0.451…0.465 | Effectively no neck: the head sits directly on the torso. |
| Torso | front 445 + back 417 | x ±0.173, y −0.17…0.139, z 0.072…0.474 | Pear/bean shape with a slight belly and no chest detail. |
| Arms + hands | 671 + 637 per side | x ±0.128…0.361, z 0.132…0.451 | Short tubes. Rest pose is an **A-pose ~44° below horizontal**. Shoulder at z 0.409, wrist at z 0.256. Hands are droopy mittens: 3 fingers (index, middle, pinky bones) + thumb, no ring finger. |
| Legs + feet | 324 + sole 53 per side | x ±0.017…0.176, z −0.030…0.193 | Very short stubby columns, no toes, flat soles. Hip z 0.185, knee 0.094, ankle 0.005. |
| Tail | 636 + tip 2×192 | x −0.03…0.118, y 0.084…0.475, z 0.101…0.494 | Thin S-curve leaving the lower back, offset slightly to the character's left (+X). Cream spade/arrowhead tip at y 0.43, z 0.44. |

**Ratios**: head height / height without horns = 0.58 (≈1.7 heads tall). Head width = 1.5× torso width. Arm length (shoulder→wrist) 0.225. Leg length (hip→ankle) 0.18. At full raise the wrist reaches z ≈0.63 and the fingertips ≈0.73 (forehead level), so **hands cannot touch the top of the head or the horns**.

## 3. Art style (use in prompts)
Stylised 3D collectible / designer-vinyl-toy chibi in a Pixar-lite look. Shapes are soft, rounded and inflated, with no hard edges. Surfaces are smooth and slightly matte with a subtle sculpted micro-surface from the normal map. Skin is a single saturated colour, darker in cavities and under the head, slightly lighter on the belly and limb fronts (baked hand-painted gradient, no patterns). Horns and tail tip are a slightly grungy bone-cream colour. The expression is grumpy and mischievous. Traits are miniature real-world objects: their materials are realistic, but their proportions are fitted to the chibi (e.g. the cap has stitched panels and fabric weave in the normal map, the vest is glossy chrome armour plates, the shorts are a crisp checkerboard). Do not use outlines or cel shading.

## 4. Mesh / topology spec
- Fully triangulated, sculpt/decimate-style topology (not quad edge-flow). Median edge ≈0.014, min ≈0, max 0.075.
- Every face has smooth shading. Custom split normals are stored (`custom_normal` attribute); keep them on export.
- One UV map `UVMap` per object, one 0–1 atlas per material. Unused UV space is filled with **#b66f6f**.
- The body has 2,112 open boundary edges because the islands are separate shells. This is by design, so don't "fix" it.
- Example trait budgets: cap 3.6k verts/6.4k tris, vest + shorts 4.8k/8.6k, fire 2k/3.6k, glasses 128/160 (flat-shaded, low poly). **New traits should target 1k–9k tris** and use smooth shading unless the object is hard-surface.

## 5. Materials & textures
Every material uses the same node graph (as imported from glTF):
`Image(base, sRGB) → BSDF.BaseColor`; `Image(ORM, Non-Color) → SeparateColor: G→Roughness, B→Metallic`; `Image(normal, Non-Color) → NormalMap → BSDF.Normal`. IOR 1.5, Specular 0.5, Alpha 1, blend mode HASHED, no backface culling.
In the FBX variants, base colour → BSDF directly, the normal map is `Image_2` (missing), and the texture's alpha is wired to BSDF Alpha (always 1). There is no ORM texture, so roughness is 0.5 and metallic 0.

| Example material | Used by | Base / ORM / Normal | Character |
|---|---|---|---|
| `Implingz_02_body` (.001/.006 dupes) | body, tail, horns | Image_1 / Image_0 / Image_2 | ORM ≈ #ff9100 → roughness 0.57, metallic 0 |
| `Implingz_02_costume.001/.002` | vest+shorts, cap, fire | Image_4 / Image_3 / Image_5 | roughness ≈0.47; chrome vest areas #ff4fff → metallic 1, roughness 0.31 |
| `Material.004` | glasses | Image_7 / Image_6 / Image_5 | copies of the costume maps |

**Body colour palette** (median of base texture; shadow = p10 torso, highlight = p90 head):
| Variant | Head mid | Torso mid | Shadow | Highlight |
|---|---|---|---|---|
| blue | #001fa6 | #0031ca | #001477 | #0034d2 |
| cyan | #006b75 | #00858f | #00555d | #008a94 |
| green | #37802c | #449a36 | #2e6a23 | #469f39 |
| khaki | #7c724f | #978957 | #665f48 | #9b8e59 |
| pink | #a15d63 | #c76e77 | #824f53 | #cc717a |
| purple | #4e008a | #6b00ab | #35006c | #6f00b1 |
| red | #780000 | #970000 | #600000 | #9c0000 |
| silver | #767676 | #8e8d8d | #636362 | #929292 |
| gold (tex only) | #977400 | #b18a00 | #825f00 | #b58f00 |
| diamond (tex only) | #7ac6ff | #87e0ff | #6f94e2 | #8be5ff |
| jooba example (Image_1) | ≈#c44d63 rose | | | |

Fixed colours in every variant: horns #c8bdb1 (base shadow ≈#736456), tail tip #c5b8a1. Eye colours are fixed too.
**To make a new colour variant**, recolour only the skin-coloured UV regions of an existing `<color>_texture.png` (hue-shift and keep the luminance gradient). Leave the horns, tail tip and eyes untouched.

## 6. Example traits in jooba_imp.glb (where traits attach)
| Object | Trait | Bounds | Skinning |
|---|---|---|---|
| `Mesh002_1` | red baseball cap. Horns poke through it, brim faces −Y. | x ±0.288, y −0.376…0.286, z 0.518…0.988 | 100% `neck_02` |
| `fire_low` | flames sitting on the cap (top + sides) | z 0.665…1.109 | 100% `neck_02` |
| `glass_low` | red/blue 3D glasses, white frame | x ±0.205, y −0.282…−0.253, z 0.533…0.638 (just in front of the eyes at y −0.247) | 100% `neck_02` |
| `Cloth001` | chrome armour vest + checkered shorts. In this example it **also replaces the legs and feet**. | x ±0.189, y −0.187…0.153, z 0.005…0.468 | skinned, ≤4 influences (pelvis, spine_01–05, clavicles, arms, legs) |
| `Cloth`, `neck_02001`, `Tail`, `Mesh002001` | the body, split into torso + arms, head + ears, tail, horns | (match the FBX body exactly) | `Cloth` skinned; head/horns rigid `neck_02`; tail rigid `spine_01` |

**Slot anchors for new traits**:
- Head / hat: wraps the skull above z ≈0.75, leaves room for or wraps around the horns (horn roots at x ±0.14–0.25, z 0.76–0.85), sits between the ears.
- Eyewear: plane at y ≈ −0.26…−0.28, eye centres x ±0.09, z 0.62.
- Mouth items: z ≈0.53, y ≈ −0.26.
- Torso clothing: hugs x ±0.18, z 0.07–0.47, opening for the tail at the back (y ≈0.08, z 0.1–0.25).
- Back items (wings, backpack): anchor near y 0.14, z 0.30–0.45, weight to `spine_05`.
- Held items: at `hand_l`/`hand_r` (±0.297, −0.039, 0.256), weight to the hand bone.

## 7. Skeleton
The armature object is named `imp_rig` in `Rigged/imp_base_rigged.blend` (`Scene` in jooba_imp.glb), at identity transform (armature space = world). All bones are deform, rotation mode QUATERNION, with no constraints, IK or animations.

```
root(0,0,0)
├ pelvis(0,-.006,.194)
│ ├ spine_01(.207)→spine_02(.230)→spine_03(.254)→spine_04(.284)→spine_05(.350)
│ │   spine_05 ├ neck_01(.448)→neck_02(0,-.021,.535)→head(0,-.039,.620)
│ │            ├ clavicle_l(.105,.005,.414)→upperarm_l(.139,.007,.409)[+upperarm_twist_01/02_l]
│ │            │   →lowerarm_l(.227,-.005,.330)[+lowerarm_twist_01/02_l]→hand_l(.297,-.039,.256)
│ │            │      hand_l → thumb_01-03, index_metacarpal→index_01-03, middle_metacarpal→middle_01-03,
│ │            │               ring_metacarpal→ring_01-03, pinky_metacarpal→pinky_01-03
│ │            └ clavicle_r … mirror (x negated)
│ ├ thigh_l(.105,-.015,.185)[+thigh_twist_01/02_l]→calf_l(.110,-.015,.094)[+calf_twist_01/02_l]→foot_l(.113,-.008,.005)→ball_l(.117,-.039,-.010)
│ └ thigh_r … mirror
├ ik_foot_root→ik_foot_l, ik_foot_r     (unweighted UE helpers)
├ ik_hand_root→ik_hand_gun→ik_hand_l, ik_hand_r
├ interaction, center_of_mass
```
(Coordinates are bone heads. Spine and neck heads have x = 0, so only z is shown.)

**Skin-weight facts (important for posing)**:
- `head` has **no weights**. The whole head, ears, horns and anything worn on the head follow **`neck_02`** (neck_01 blends 82 verts at the base). **Rotate `neck_02` to move the head.**
- `upperarm_*` has no weights; `upperarm_twist_01_*` carries the upper arm. Rotating `upperarm_*` still works because the twist bone is its child.
- The tail is rigid on `spine_01`. There are **no tail bones**, so the tail cannot bend; it only follows the hips.
- Unweighted (safe to ignore): root, spine_02, head, ring_*, *_03 finger tips (nearly), all twist bones except upperarm_twist_01, ball_*, ik_*, interaction, center_of_mass.
- Body skinning uses ≤4 influences per vertex. Legs/feet are on thigh/calf/foot.
- Bone tails and rolls came from the glTF import (spine tails point to −X), so **don't trust local axes**. Use the world-axis helper below.

## 8. Posing (verified)
Use this helper. It rotates a bone about an **armature/world axis** through its head, whatever the bone's roll. Pose parents before children.
```python
import bpy, math
from mathutils import Matrix
arm = bpy.data.objects.get("imp_rig") or bpy.data.objects["Scene"]
def rot(bone, axis, deg):  # axis: 'X','Y','Z' (world)
    pb = arm.pose.bones[bone]; M = pb.matrix.copy(); p = M.to_translation()
    pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-p) @ M
    bpy.context.view_layer.update()
# reset: for pb in arm.pose.bones: pb.matrix_basis.identity()
```
| Goal | Call (sign verified by render) |
|---|---|
| Raise left arm sideways | `rot("upperarm_l","Y",-deg)` (−80 ≈ horizontal+) |
| Raise right arm sideways | `rot("upperarm_r","Y",+deg)` |
| Swing arm forward / back | `rot("upperarm_*","X",-deg)` / `+deg` |
| Bend elbow | rotate `lowerarm_*` the same way as the upper arm, ≤ 100° |
| Leg forward (step/kick) / back | `rot("thigh_*","X",-deg)` / `+deg`; knee: `calf_*` X `+deg` bends it back |
| Head turn to character's left / right | `rot("neck_02","Z",+deg)` / `-deg` |
| Head nod down / look up | `rot("neck_02","X",+deg)` / `-deg` |
| Head tilt toward left / right shoulder | `rot("neck_02","Y",+deg)` / `-deg` |
| Lean torso | same axes on `spine_03` and/or `spine_05` (split the angle) |
| Whole-body move / turn | `rot("pelvis",…)` or move the `Scene` object |
| Curl fingers | left hand: `index/middle/pinky_01..02_l` about Y +deg; right: Y −deg (verified for index_01; hands hang palm-in) |

**Pose limits (chibi proportions)**: keep head turn within ±35°, nod/tilt within ±20° (beyond that, ears and horns hit the shoulders). Arm raise beyond about −110°/+110° clips into the ears and head. Fingertips can't reach above the forehead (z ≈0.73). Legs are 0.18 long, so a step over ±45° looks broken. The tail doesn't follow poses except through the pelvis.

## 9. Workflows
### 9.0 Pose or recolour (easiest)
Open `Rigged/imp_base_rigged.blend`, point node `BASE_COLOR`'s image at `//../Body/textures/<color>_texture.png`, and pose with §8. Running headless: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b <file> --python script.py`.

### 9.1 Fix a body FBX's textures after import
```python
T = r"C:\Users\lucas\Documents\Blender_Impz\Body\textures"
for i in bpy.data.images:
    if "_texture" in i.name.lower(): i.filepath = T + r"\<color>_texture.png"; i.reload()   # base (+ ".001" copy)
    if i.name.startswith("Image_2"): i.filepath = T + r"\body_normal.png"; i.reload()
```
Without the normal map, EEVEE shows a **light/dark seam down the middle of the head** (the missing texture renders magenta, which skews the normals on the mirrored UV halves). Relinking it removes the seam (verified).

### 9.2 Rig a body variant from scratch (verified; this is how `Rigged/imp_base_rigged.blend` was built)
1. Import `jooba_imp.glb`. Delete `Mesh002_1`, `fire_low`, `glass_low`, `Icosphere`.
2. Duplicate `Cloth`, `Cloth001`, `neck_02001`, `Tail`, `Mesh002001`, join them into `WEIGHT_SRC`, and remove its modifiers. Delete the originals.
3. Import `Body/<color>_imp.fbx` (object `model`). Create an empty vertex group for each of the 89 bone names.
4. Add a Data Transfer modifier to `model`: source `WEIGHT_SRC`, Vertex Data → Vertex Groups, mapping *Nearest Face Interpolated*, layers All → By Name. Apply it.
5. Parent `model` to `Scene` and add an Armature modifier. In Weight Paint mode, run Limit Total (4) and then Normalize All. Delete `WEIGHT_SRC`.
6. Fix the textures as in §9.1 (after the glb import, the FBX normal map may be named `Image_2.001`; point it at the Image_2 png).
Positions match the glb body to within 1e-3, so weights transfer 1:1. The feet take theirs from the `Cloth001` legs.

### 9.3 Make a new trait (checklist)
1. Model it around the rest-pose body, using the slot anchors in §6 and the bounds in §2. Keep it inside or just outside the skin (offset 2–5 mm). Don't block the eyes unless it's eyewear.
2. Triangulated or quads are both fine. Use 1k–9k tris, smooth shading, one UV map, a 1000×1000 atlas, Principled BSDF with base + ORM + normal maps, roughness 0.4–0.6 unless metal or glass.
3. **Naming and storage (user rule):** every trait is named `<traittype>_<traitname>`, lowercase, with spaces turned into `_` (e.g. `head_cap`, `eyes_3d_glasses`, `back_angel_wings`). The object, mesh, `.blend` and `.glb` all use that name. Apply all transforms (location 0, rotation 0, scale 1), origin at the world origin.
   - `Traits/<TraitType>/<name>.blend` and `<name>.glb`: the trait alone, standalone, at its worn position, textures packed or embedded, with no rig and no modifiers. Trait-type folders: `Head`, `Eyes`, `Clothing`, `Back`, `Body`.
   - `Traits/<TraitType>/source/<name>/`: `build_<name>.py`, its texture PNGs, and `<name>_on_imp.blend` (a preview on the rigged imp, with camera). Open it with `Traits/view_in_blender.py`.
   - Done example: `Traits/Head/head_cap.*`.
4. Skinning: the standalone file keeps the vertex group (rigid head items get 100% `neck_02`). To wear a trait, parent it to `imp_rig` and add an Armature modifier. Clothing copies body weights (Data Transfer as in §9.2 from the rigged body), ≤4 influences. Back items get `spine_05`; held items get `hand_*`.
5. Export glTF (.glb), +Y up, with textures embedded and custom normals included.
6. Check it in a test pose from §8 (arm raise, head turn ±30°) for clipping.

## 10. Prompt template (for generating a trait)
> Stylised 3D trait for an "Impz" chibi imp (1.155 m tall, head = 58% of height, head sphere 0.53 W × 0.585 H centred z 0.69; faces −Y; +Z up). Trait: **<name>, slot <head/eyes/mouth/clothing/back/hand>**, fitted to <anchor from §6>. Style: designer-vinyl-toy, soft inflated shapes, realistic small-scale materials, PBR (base/ORM/normal 1000²), matte unless the material is metal or glass, no outlines. 1k–9k tris, smooth shading, single UV atlas. Must not cover the eyes or clip the horns (roots at x ±0.14–0.25, z 0.76–0.85) or ears (x ±0.25–0.435, z 0.57–0.81). Skin to `neck_02` (head items) / copy body weights (clothing).

## 11. Known issues
- Body FBXs: textures aren't embedded, the normal map is missing, and image paths point to the author's Downloads folder (§9.1). There's no rig (use `Rigged/`).
- jooba_imp.glb: stray `Icosphere`; messy object names; duplicate materials (`body`, `.001`, `.006`; costume `.001`/`.002`/`Material.004` share the same maps); legs/feet live inside the clothing mesh `Cloth001`.
- No tail bones, and the head bone is unused (§7).
