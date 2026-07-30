import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Consola central del Nucleo de la Rectoria (Capitulo 17: el jugador
# debe "Proteger la consola"). Debe leerse claramente como el objeto
# mas importante del Nucleo: podio circular con 4 pantallas radiales
# inclinadas hacia afuera y un anillo de luces de alarma en la base,
# mas un beacon central. Se ubica conceptualmente en el centro de la
# sala de 35x35 m (SM_NucleoBlockout_Rectoria_A).
#
# Los materiales se asignan por sub-objeto ANTES del join final (ver
# nota en SM_Terminal_Rectoria_A.py) para evitar el bug de
# clasificacion por posicion ya visto en el proyecto (umbral flojo
# que pinto una pared completa con el material de una luz pequena).

BASE_R = 0.9
BASE_H = 0.15
COLUMN_R = 0.35
COLUMN_H = 1.0
TOP_R = 0.75
TOP_H = 0.08
BEACON_R = 0.15
BEACON_H = 0.3

body_parts = []
screen_parts = []
ring_parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


# Cuerpo principal: base, columna, disco superior (~1.5 m de ancho).
add_cyl("BasePlatform", BASE_R, BASE_H, (0.0, 0.0, BASE_H / 2.0), body_parts)
add_cyl("Column", COLUMN_R, COLUMN_H, (0.0, 0.0, BASE_H + COLUMN_H / 2.0), body_parts)
add_cyl("TopDisc", TOP_R, TOP_H, (0.0, 0.0, BASE_H + COLUMN_H + TOP_H / 2.0), body_parts)

# 4 pantallas radiales, inclinadas hacia afuera y ligeramente hacia
# arriba, orientadas para ser visibles desde cualquier lado del podio.
SCREEN_R = 0.58
SCREEN_Z = BASE_H + COLUMN_H + TOP_H + 0.20
SCREEN_TILT = math.radians(-25.0)
for i in range(4):
    theta = math.radians(i * 90.0)
    sx = SCREEN_R * math.sin(theta)
    sy = -SCREEN_R * math.cos(theta)
    add_box("Screen_{:02d}".format(i), 0.4, 0.03, 0.35, (sx, sy, SCREEN_Z), screen_parts,
            rot=(SCREEN_TILT, 0.0, theta))

# Anillo de luces de alarma en el borde de la base (16 segmentos),
# separadas de la superficie de la plataforma (no coincidentes).
RING_R = 0.82
RING_Z = BASE_H + 0.03
for i in range(16):
    theta = math.radians(i * (360.0 / 16.0))
    lx = RING_R * math.sin(theta)
    ly = -RING_R * math.cos(theta)
    add_box("RingLight_{:02d}".format(i), 0.07, 0.07, 0.05, (lx, ly, RING_Z), ring_parts,
            rot=(0.0, 0.0, theta))

# Beacon central (indicador de estado general de la consola).
add_cyl("Beacon", BEACON_R, BEACON_H, (0.0, 0.0, BASE_H + COLUMN_H + TOP_H + BEACON_H / 2.0), ring_parts)


def join_group(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.active_object


body_obj = join_group(body_parts)
screen_obj = join_group(screen_parts)
ring_obj = join_group(ring_parts)

mat_body = bpy.data.materials.new(name="M_Metal_ConsoleBody")
mat_body.use_nodes = True
bsdf_body = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_body:
    bsdf_body.inputs["Base Color"].default_value = (0.30, 0.31, 0.33, 1.0)
    bsdf_body.inputs["Roughness"].default_value = 0.35
    bsdf_body.inputs["Metallic"].default_value = 0.7
body_obj.data.materials.clear()
body_obj.data.materials.append(mat_body)

mat_screen = bpy.data.materials.new(name="M_Emit_ConsoleScreen")
mat_screen.use_nodes = True
bsdf_screen = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_screen:
    bsdf_screen.inputs["Base Color"].default_value = (0.2, 0.75, 0.95, 1.0)
    if "Emission Color" in bsdf_screen.inputs:
        bsdf_screen.inputs["Emission Color"].default_value = (0.35, 0.85, 1.0, 1.0)
        bsdf_screen.inputs["Emission Strength"].default_value = 4.0
screen_obj.data.materials.clear()
screen_obj.data.materials.append(mat_screen)

mat_ring = bpy.data.materials.new(name="M_Emit_ConsoleRing")
mat_ring.use_nodes = True
bsdf_ring = mat_ring.node_tree.nodes.get("Principled BSDF")
if bsdf_ring:
    bsdf_ring.inputs["Base Color"].default_value = (1.0, 0.3, 0.08, 1.0)
    if "Emission Color" in bsdf_ring.inputs:
        bsdf_ring.inputs["Emission Color"].default_value = (1.0, 0.35, 0.1, 1.0)
        bsdf_ring.inputs["Emission Strength"].default_value = 3.5
ring_obj.data.materials.clear()
ring_obj.data.materials.append(mat_ring)

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
screen_obj.select_set(True)
ring_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ProtectionConsole_Rectoria_A"
mesh_obj.data.name = "SM_ProtectionConsole_Rectoria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.765))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ProtectionConsole_Rectoria_A_00"
collision_obj.scale = (1.8, 1.8, 1.53)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_ProtectionConsole_Rectoria_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_ProtectionConsole_Rectoria_A.fbx"

bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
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
