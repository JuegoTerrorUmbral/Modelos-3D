import bpy
import math
import random

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Arbol perimetral de la Plaza: blockout organico (tronco con curva y
# raices, un par de ramas, copa en varios bultos), para que no se lea
# como un poste de luz. Sigue sin hojas individuales (Guia, seccion 16).

random.seed(3)

TRUNK_H = 6.0
TRUNK_BASE_R = 0.45
TRUNK_TOP_R = 0.20
TREE_TOTAL_H = 15.0

trunk_parts = []

# --- raices/base ensanchada ---
bpy.ops.mesh.primitive_cone_add(radius1=TRUNK_BASE_R * 1.6, radius2=TRUNK_BASE_R, depth=0.6,
                                 location=(0.0, 0.0, 0.3), vertices=10)
root_flare = bpy.context.active_object
root_flare.name = "RootFlare"
trunk_parts.append(root_flare)

# --- tronco en segmentos con leve curva organica (offset horizontal
# progresivo) en vez de un cono perfectamente recto ---
n_segments = 5
seg_h = (TRUNK_H - 0.6) / n_segments
offset_x, offset_y = 0.0, 0.0
prev_r = TRUNK_BASE_R
for i in range(n_segments):
    t = i / (n_segments - 1)
    r_top = TRUNK_BASE_R + (TRUNK_TOP_R - TRUNK_BASE_R) * ((i + 1) / n_segments)
    seg_z = 0.6 + seg_h * (i + 0.5)
    # curva: pequeno desplazamiento acumulado, distinto por segmento
    offset_x += random.uniform(-0.12, 0.12) * (0.4 + t)
    offset_y += random.uniform(-0.08, 0.08) * (0.4 + t)
    bpy.ops.mesh.primitive_cone_add(radius1=prev_r, radius2=r_top, depth=seg_h * 1.05,
                                     location=(offset_x, offset_y, seg_z), vertices=10)
    seg = bpy.context.active_object
    seg.name = "TrunkSeg_{:02d}".format(i)
    trunk_parts.append(seg)
    prev_r = r_top

trunk_top_z = 0.6 + TRUNK_H - 0.6
trunk_top_xy = (offset_x, offset_y)

# --- un par de ramas que salen del tronco antes de la copa ---
branch_parts = []
for i, (bz_frac, angle_deg, blen) in enumerate([
    (0.55, 40.0, 1.8),
    (0.7, 200.0, 1.5),
    (0.85, 300.0, 1.3),
]):
    bz = 0.6 + TRUNK_H * bz_frac
    angle = math.radians(angle_deg)
    bx = trunk_top_xy[0] * bz_frac + math.cos(angle) * blen * 0.5
    by = trunk_top_xy[1] * bz_frac + math.sin(angle) * blen * 0.5
    bpy.ops.mesh.primitive_cone_add(radius1=0.14, radius2=0.05, depth=blen, location=(bx, by, bz),
                                     vertices=8)
    branch = bpy.context.active_object
    branch.name = "Branch_{:02d}".format(i)
    branch.rotation_euler[0] = math.radians(60.0)
    branch.rotation_euler[2] = angle
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    branch_parts.append(branch)

trunk_parts.extend(branch_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in trunk_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = trunk_parts[0]
bpy.ops.object.join()
trunk = bpy.context.active_object
trunk.name = "Trunk"

mat_trunk = bpy.data.materials.new(name="M_Bark_TreeTrunk")
mat_trunk.use_nodes = True
bsdf_t = mat_trunk.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.24, 0.16, 0.10, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.95
trunk.data.materials.append(mat_trunk)

# --- copa: varios bultos superpuestos (icospheres irregulares) en vez de
# una sola esfera perfecta ---
canopy_center = (trunk_top_xy[0], trunk_top_xy[1], trunk_top_z + 3.5)
CANOPY_BLOBS = [
    (0.0, 0.0, 0.0, 4.0),
    (1.8, 0.8, -0.5, 2.6),
    (-1.6, -1.0, 0.3, 2.8),
    (0.3, -1.8, 0.6, 2.4),
    (-0.8, 1.6, -0.2, 2.5),
]
canopy_objs = []
for i, (dx, dy, dz, radius) in enumerate(CANOPY_BLOBS):
    loc = (canopy_center[0] + dx, canopy_center[1] + dy, canopy_center[2] + dz)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=radius, location=loc, subdivisions=2)
    blob = bpy.context.active_object
    blob.name = "CanopyBlob_{:02d}".format(i)
    blob.scale = (1.0, 1.0, 0.8)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    canopy_objs.append(blob)

bpy.ops.object.select_all(action='DESELECT')
for b in canopy_objs:
    b.select_set(True)
bpy.context.view_layer.objects.active = canopy_objs[0]
bpy.ops.object.join()
canopy = bpy.context.active_object
canopy.name = "Canopy"

mat_canopy = bpy.data.materials.new(name="M_Foliage_TreeCanopy")
mat_canopy.use_nodes = True
bsdf_c = mat_canopy.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.16, 0.32, 0.13, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.85
canopy.data.materials.append(mat_canopy)

bpy.ops.object.select_all(action='DESELECT')
trunk.select_set(True)
canopy.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Tree_PlazaCentral_A"
mesh_obj.data.name = "SM_Tree_PlazaCentral_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.03)
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.mesh.primitive_cylinder_add(radius=TRUNK_BASE_R, depth=TRUNK_H,
                                     location=(0.0, 0.0, TRUNK_H / 2.0), vertices=10)
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Tree_PlazaCentral_A_00"
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Plaza\\SM_Tree_PlazaCentral_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
