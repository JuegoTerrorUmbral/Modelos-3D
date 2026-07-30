import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Habitacion doble de Residencias (ARC-RES-002).
# (seccion 10.16: "Dobles: 4.5 x 5 m".) Modulo repetible.
# Origen local propio: el edificio no tiene plano de planta todavia
# (mismo criterio ya usado en el resto del campus).
#
# CORREGIDO (revision de usuario): "doble" significa ocupacion doble,
# no cama doble -- el usuario rechazo SM_Bed_Doble_Residencias_A
# (eliminado) y pidio 2 camas individuales separadas (cada una con 1
# almohada, reutilizando 2x SM_Bed_Individual_Residencias_A), 2
# escritorios con silla (2x SM_StudyDesk_Residencias_A), 2 armarios de
# ropa (2x SM_Wardrobe_Residencias_A) y 2 armarios aereos sobre las
# camas (2x SM_OverheadCabinet_Residencias_A); ninguno de estos se fija
# en el blockout, son props sueltos para acomodar en Unreal. Tambien se
# agrega un nicho de bano privado con ducha en la esquina
# trasera-derecha (pared propia + puerta interior), sin cambiar el
# footprint exterior de la habitacion. SM_BathroomSet_Residencias_A
# esta dimensionado para entrar en este nicho (1.6 x 1.8 m).

ROOM_W = 4.5
ROOM_D = 5.0
FLOOR_THICK = 0.20
WALL_THICK = 0.25
WALL_H = 3.2

DOOR_W = 0.9
DOOR_H = 2.4

BATH_W = 1.6
BATH_D = 1.8
PARTITION_THICK = 0.12
INNER_DOOR_W = 0.8
INNER_DOOR_H = 2.1

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


half_w = ROOM_W / 2.0
half_d = ROOM_D / 2.0

add_box("Floor", ROOM_W, ROOM_D, FLOOR_THICK, (0.0, 0.0, -FLOOR_THICK / 2.0))

front_side_w = (ROOM_W - DOOR_W) / 2.0
add_box("Wall_Front_L", front_side_w, WALL_THICK, WALL_H,
        (-half_w + front_side_w / 2.0, -half_d + WALL_THICK / 2.0, WALL_H / 2.0))
add_box("Wall_Front_R", front_side_w, WALL_THICK, WALL_H,
        (half_w - front_side_w / 2.0, -half_d + WALL_THICK / 2.0, WALL_H / 2.0))
add_box("Wall_Front_Header", DOOR_W, WALL_THICK, WALL_H - DOOR_H,
        (0.0, -half_d + WALL_THICK / 2.0, WALL_H - (WALL_H - DOOR_H) / 2.0))

add_box("Wall_Back", ROOM_W, WALL_THICK, WALL_H, (0.0, half_d - WALL_THICK / 2.0, WALL_H / 2.0))
add_box("Wall_Left", WALL_THICK, ROOM_D, WALL_H, (-half_w + WALL_THICK / 2.0, 0.0, WALL_H / 2.0))
add_box("Wall_Right", WALL_THICK, ROOM_D, WALL_H, (half_w - WALL_THICK / 2.0, 0.0, WALL_H / 2.0))

# --- nicho de bano privado, esquina trasera-derecha ---
inner_x_max = half_w - WALL_THICK
inner_y_max = half_d - WALL_THICK
nook_x0 = inner_x_max - BATH_W
nook_y0 = inner_y_max - BATH_D

add_box("Bath_Wall_Side", PARTITION_THICK, BATH_D + PARTITION_THICK, WALL_H,
        (nook_x0, (nook_y0 + inner_y_max) / 2.0, WALL_H / 2.0))

front_solid_w = BATH_W - INNER_DOOR_W
add_box("Bath_Wall_Front_Solid", front_solid_w, PARTITION_THICK, WALL_H,
        (inner_x_max - front_solid_w / 2.0, nook_y0, WALL_H / 2.0))
add_box("Bath_Wall_Front_Header", INNER_DOOR_W, PARTITION_THICK, WALL_H - INNER_DOOR_H,
        (nook_x0 + INNER_DOOR_W / 2.0, nook_y0, WALL_H - (WALL_H - INNER_DOOR_H) / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_HabitacionDobleBlockout_Residencias_A"
mesh_obj.data.name = "SM_HabitacionDobleBlockout_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Floor_HabitacionDobleResidencias_ABlockout")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.55, 0.53, 0.50, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.6

mat_wall = bpy.data.materials.new(name="M_Wall_HabitacionDobleResidencias_ABlockout")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.80, 0.79, 0.76, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_floor)
mesh_obj.data.materials.append(mat_wall)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > 0.0:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -FLOOR_THICK / 2.0))
col_floor = bpy.context.active_object
col_floor.name = "UCX_SM_HabitacionDobleBlockout_Residencias_A_00"
col_floor.scale = (ROOM_W, ROOM_D, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_floor.display_type = 'WIRE'
col_floor.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_HabitacionDobleBlockout_Residencias_A.blend")

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_HabitacionDobleBlockout_Residencias_A.fbx",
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
