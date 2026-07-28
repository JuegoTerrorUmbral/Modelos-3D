import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Taller del edificio de Mantenimiento (ARC-MAN-001).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion 10.4:
# "Planta: 40 x 25 m. Altura: 7 m. Taller: 20 x 20 m".) A diferencia de
# Biblioteca/Generales/Educacion, Mantenimiento SI da su altura de
# techo explicita (7 m, no "cuatro pisos"): es una nave industrial de
# un solo nivel, no un edificio de varios pisos.
# Puerta industrial (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt,
# seccion "PUERTA INDUSTRIAL": ancho 3.50-5.00 m, alto 4.00-5.50 m); se
# eligio 4.00 x 4.00 m para dar paso a vehiculos/equipo grande.
# Origen local propio: el edificio (40x25 m) no tiene plano de planta
# todavia, mismo criterio ya usado en Educacion y en el aula de
# Generales.

ROOM_W = 20.0
ROOM_D = 20.0
FLOOR_THICK = 0.20
WALL_THICK = 0.25
WALL_H = 7.0

DOOR_W = 4.0
DOOR_H = 4.0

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

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_TallerBlockout_Mantenimiento_A"
mesh_obj.data.name = "SM_TallerBlockout_Mantenimiento_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Floor_TallerMantenimientoBlockout")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.35, 0.34, 0.33, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.7

mat_wall = bpy.data.materials.new(name="M_Wall_TallerMantenimientoBlockout")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.60, 0.58, 0.55, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.85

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
col_floor.name = "UCX_SM_TallerBlockout_Mantenimiento_A_00"
col_floor.scale = (ROOM_W, ROOM_D, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_floor.display_type = 'WIRE'
col_floor.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Mantenimiento\\SM_TallerBlockout_Mantenimiento_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
