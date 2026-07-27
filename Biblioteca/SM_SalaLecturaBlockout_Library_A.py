import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Sala de lectura de la Biblioteca Central (ARC-LIB-010).
# Ampliacion de Fase 1: esta sala estaba explicitamente excluida del
# alcance original ("No incluye sala de lectura, sala de computadoras,
# salas grupales ni sotano 2"). No tiene dimensiones oficiales en
# Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt (seccion 10.1
# solo lista vestibulo/vigilancia/coleccion/sotanos), asi que se elige
# un tamano razonable para la sala de lectura mas grande de una
# biblioteca universitaria: 14 x 16 m.
# Igual que el aula de Generales (ARC-GEN-005), esta sala usa un
# origen LOCAL propio: todavia no existe un plano de pasillos que
# conecte las salas nuevas (lectura, computadoras, grupales) con el
# resto de la planta baja ya construida (vestibulo, recepcion,
# vigilancia, coleccion restringida), asi que no se le asigna todavia
# una posicion final en el mundo compartido del edificio.
# Techo a 4.5 m, igual que el resto de la planta baja, para mantener
# consistencia de escala en toda la planta.
# Puerta principal de 1.80 m (equivalente a una puerta interior doble),
# centrada en la pared frontal (-Y), mismo criterio que las demas
# puertas interiores del edificio (INNER_DOOR_W en
# SM_VestibuloBlockout_Library_A.py).

ROOM_W = 14.0
ROOM_D = 16.0
FLOOR_THICK = 0.20
WALL_THICK = 0.25
WALL_H = 4.5

DOOR_W = 1.80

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
add_box("Wall_Front_Header", DOOR_W, WALL_THICK, WALL_H - 2.4,
        (0.0, -half_d + WALL_THICK / 2.0, WALL_H - (WALL_H - 2.4) / 2.0))

add_box("Wall_Back", ROOM_W, WALL_THICK, WALL_H, (0.0, half_d - WALL_THICK / 2.0, WALL_H / 2.0))
add_box("Wall_Left", WALL_THICK, ROOM_D, WALL_H, (-half_w + WALL_THICK / 2.0, 0.0, WALL_H / 2.0))
add_box("Wall_Right", WALL_THICK, ROOM_D, WALL_H, (half_w - WALL_THICK / 2.0, 0.0, WALL_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SalaLecturaBlockout_Library_A"
mesh_obj.data.name = "SM_SalaLecturaBlockout_Library_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Floor_SalaLecturaBlockout")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.55, 0.53, 0.50, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.6

mat_wall = bpy.data.materials.new(name="M_Wall_SalaLecturaBlockout")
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
col_floor.name = "UCX_SM_SalaLecturaBlockout_Library_A_00"
col_floor.scale = (ROOM_W, ROOM_D, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_floor.display_type = 'WIRE'
col_floor.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_SalaLecturaBlockout_Library_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
