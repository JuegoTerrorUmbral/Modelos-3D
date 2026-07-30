import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Set de bano privado, Residencias (NUEVO, FUR-RES-010). El usuario
# pidio que cada habitacion (individual y doble) tenga su propio bano
# con ducha; se agrego un nicho de bano (1.6 x 1.8 m) a ambos blockouts
# (SM_HabitacionIndividualBlockout_Residencias_A y
# SM_HabitacionDobleBlockout_Residencias_A) y este set de artefactos
# fijos (ducha de esquina + inodoro + lavamanos) esta dimensionado para
# entrar en ese nicho. No hay medidas oficiales de bano privado en el
# guion (solo "Bano universitario: 6x8 m", que es para servicios
# publicos), asi que se usaron medidas estandar de plomeria
# residencial. Pivote: centro inferior del conjunto.
#
# Material asignado a cada pieza ANTES del join final (no por posicion
# despues), para evitar el bug recurrente del proyecto donde un umbral
# de posicion termina pintando una cara grande vecina del color
# equivocado.

FOOT_W = 1.6
FOOT_D = 1.8

SHOWER_SIZE = 0.9
TOILET_W = 0.38
TOILET_D = 0.55
SINK_W = 0.5
SINK_D = 0.42

mat_ceramic = bpy.data.materials.new(name="M_Ceramic_BathroomFixtures")
mat_ceramic.use_nodes = True
bsdf_c = mat_ceramic.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.92, 0.92, 0.90, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.2

mat_metal = bpy.data.materials.new(name="M_Metal_BathroomFixtures")
mat_metal.use_nodes = True
bsdf_m = mat_metal.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.25
    if "Metallic" in bsdf_m.inputs:
        bsdf_m.inputs["Metallic"].default_value = 0.9

# Vidrio esmerilado placeholder (sin Transmission real: en EEVEE legacy
# sin pantalla de refraccion se ve casi negro contra fondos oscuros,
# mismo criterio ya usado en el proyecto para vidrios especiales -- el
# efecto de vidrio real queda pendiente de la pasada de arte final).
mat_glass = bpy.data.materials.new(name="M_PLACEHOLDER_ShowerGlass")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.75, 0.88, 0.92, 0.55)
    bsdf_g.inputs["Roughness"].default_value = 0.15
    if "Alpha" in bsdf_g.inputs:
        bsdf_g.inputs["Alpha"].default_value = 0.55
mat_glass.blend_method = 'BLEND'

parts = []


def add_box(name, size_x, size_y, size_z, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    parts.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, mat, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    obj.data.materials.append(mat)
    parts.append(obj)
    return obj


# --- ducha de esquina (fondo -X, -Y del nicho) ---
shower_cx = -FOOT_W / 2.0 + SHOWER_SIZE / 2.0 + 0.05
shower_cy = -FOOT_D / 2.0 + SHOWER_SIZE / 2.0 + 0.05
add_box("ShowerTray", SHOWER_SIZE, SHOWER_SIZE, 0.05, (shower_cx, shower_cy, 0.025), mat_ceramic)
add_box("ShowerGlass_Front", SHOWER_SIZE, 0.02, 2.0,
        (shower_cx, shower_cy + SHOWER_SIZE / 2.0, 1.0), mat_glass)
add_box("ShowerGlass_Side", 0.02, SHOWER_SIZE, 2.0,
        (shower_cx + SHOWER_SIZE / 2.0, shower_cy, 1.0), mat_glass)
add_cyl("ShowerHead_Arm", 0.015, 0.15, (shower_cx - 0.3, shower_cy - 0.3, 2.05),
        mat_metal, rot=(math.radians(90.0), 0.0, 0.0))
add_cyl("ShowerHead", 0.06, 0.02, (shower_cx - 0.3, shower_cy - 0.37, 2.05),
        mat_metal, rot=(math.radians(100.0), 0.0, 0.0))

# --- inodoro (esquina +X, -Y del nicho) ---
toilet_cx = FOOT_W / 2.0 - TOILET_W / 2.0 - 0.08
toilet_cy = -FOOT_D / 2.0 + TOILET_D / 2.0 + 0.08
add_cyl("ToiletBowl", TOILET_W / 2.0, 0.38, (toilet_cx, toilet_cy + TOILET_D * 0.15, 0.19), mat_ceramic)
add_box("ToiletTank", TOILET_W * 0.9, 0.14, 0.38,
        (toilet_cx, toilet_cy - TOILET_D / 2.0 + 0.07, 0.55), mat_ceramic)
add_cyl("ToiletSeat", TOILET_W / 2.0 + 0.02, 0.03, (toilet_cx, toilet_cy + TOILET_D * 0.15, 0.385), mat_ceramic)

# --- lavamanos (cerca del frente/entrada, lado +X) ---
sink_cx = FOOT_W / 2.0 - SINK_W / 2.0 - 0.05
sink_cy = FOOT_D / 2.0 - SINK_D / 2.0 - 0.05
add_box("SinkCounter", SINK_W, SINK_D, 0.05, (sink_cx, sink_cy, 0.85), mat_ceramic)
add_cyl("SinkBasin", SINK_W / 2.0 - 0.05, 0.10, (sink_cx, sink_cy, 0.83), mat_ceramic)
for lx in (-0.16, 0.16):
    add_box("SinkLeg_{}".format(lx), 0.04, 0.04, 0.83,
            (sink_cx + lx, sink_cy + SINK_D / 2.0 - 0.05, 0.415), mat_metal)
add_cyl("SinkFaucet", 0.012, 0.25, (sink_cx, sink_cy - SINK_D / 2.0 + 0.05, 0.995),
        mat_metal, rot=(math.radians(90.0), 0.0, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_BathroomSet_Residencias_A"
mesh_obj.data.name = "SM_BathroomSet_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_BathroomSet_Residencias_A_00"
collision_obj.scale = (FOOT_W, FOOT_D, 2.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_BathroomSet_Residencias_A.blend")

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_BathroomSet_Residencias_A.fbx",
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
