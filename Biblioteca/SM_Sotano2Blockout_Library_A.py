import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Sotano 2 de la Biblioteca Central (ARC-LIB-013): 35 x 30 m
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion 10.1:
# "Sotano 2: 35 x 30 m"). A diferencia de la sala de lectura/
# computadoras/grupales, este si tiene dimension oficial, asi que se
# posiciona en el mismo sistema de coordenadas compartido del edificio,
# igual que SM_Sotano1Blockout_Library_A.py.
#
# El guion (Capitulo 1) no describe contenido para el Sotano 2 (solo
# aparece en la lista de dimensiones de la seccion 10.1), asi que este
# es un blockout vacio, sin mobiliario ni logica de acceso todavia.
#
# Se centra en el mismo X=0, Y=29.5 que el Sotano 1 (bajo la Coleccion
# Restringida), apilado directamente debajo. El Sotano 1 ocupa desde
# Z=-0.20 (subsuelo de planta baja) hasta el fondo de su propia losa de
# piso en Z=-3.90 (ver SM_Sotano1Blockout_Library_A.py: floor_top_z=
# -3.70, FLOOR_THICK=0.20). El techo del Sotano 2 se modela como una
# losa propia inmediatamente debajo de esa cota (-3.90 hacia abajo),
# para no compartir exactamente el mismo volumen que la losa de piso
# del Sotano 1 (evita duplicar geometria coincidente entre ambos
# archivos .blend cuando se ensamblen juntos en Unreal).
#
# Acceso: no definido todavia (no hay escalera ni compuerta modelada
# entre Sotano 1 y Sotano 2); se deja un marcador de referencia con la
# posicion sugerida, igual que el marcador de la compuerta en
# SM_Sotano1Blockout_Library_A.py.

ROOM_W = 35.0
ROOM_D = 30.0
WALL_THICK = 0.30
FLOOR_THICK = 0.20
CENTER_X = 0.0
CENTER_Y = 29.5

SOTANO1_FLOOR_BOTTOM_Z = -3.90
CEILING_Z = SOTANO1_FLOOR_BOTTOM_Z - FLOOR_THICK   # -4.10: techo propio del Sotano 2
ROOM_H = 3.5

floor_top_z = CEILING_Z - ROOM_H
floor_center_z = floor_top_z - FLOOR_THICK / 2.0
wall_center_z = (floor_top_z + CEILING_Z) / 2.0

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

add_box("Floor", ROOM_W, ROOM_D, FLOOR_THICK, (CENTER_X, CENTER_Y, floor_center_z))
add_box("Ceiling", ROOM_W, ROOM_D, FLOOR_THICK, (CENTER_X, CENTER_Y, CEILING_Z + FLOOR_THICK / 2.0))

add_box("Wall_Front", ROOM_W, WALL_THICK, ROOM_H,
        (CENTER_X, CENTER_Y - half_d + WALL_THICK / 2.0, wall_center_z))
add_box("Wall_Back", ROOM_W, WALL_THICK, ROOM_H,
        (CENTER_X, CENTER_Y + half_d - WALL_THICK / 2.0, wall_center_z))
add_box("Wall_Left", WALL_THICK, ROOM_D, ROOM_H,
        (CENTER_X - half_w + WALL_THICK / 2.0, CENTER_Y, wall_center_z))
add_box("Wall_Right", WALL_THICK, ROOM_D, ROOM_H,
        (CENTER_X + half_w - WALL_THICK / 2.0, CENTER_Y, wall_center_z))

bpy.ops.object.empty_add(type='PLAIN_AXES', location=(2.0, 32.0, CEILING_Z))
access_marker = bpy.context.active_object
access_marker.name = "REF_AccessFromSotano1_DoNotExport"
access_marker.empty_display_size = 0.5

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Sotano2Blockout_Library_A"
mesh_obj.data.name = "SM_Sotano2Blockout_Library_A_Mesh"

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Floor_Sotano2Blockout")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.28, 0.27, 0.26, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.85

mat_wall = bpy.data.materials.new(name="M_Wall_Sotano2Blockout")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.33, 0.31, 0.29, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_floor)
mesh_obj.data.materials.append(mat_wall)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > floor_center_z + FLOOR_THICK:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(CENTER_X, CENTER_Y, floor_center_z))
col_floor = bpy.context.active_object
col_floor.name = "UCX_SM_Sotano2Blockout_Library_A_00"
col_floor.scale = (ROOM_W, ROOM_D, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_floor.display_type = 'WIRE'
col_floor.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_Sotano2Blockout_Library_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
print("RESULT_CEILING_Z:", CEILING_Z)
print("RESULT_FLOOR_TOP_Z:", floor_top_z)
