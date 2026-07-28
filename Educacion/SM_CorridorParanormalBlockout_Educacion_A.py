import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Pasillo paranormal del edificio de Educacion (ARC-EDU-004), en su
# "estado normal" (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt,
# seccion 10.3: "Pasillo paranormal: 2.20 x 15 m en estado normal").
# Es el pasillo detras del evento "Pasillo infinito" / "Corredor que
# primero se escucha, luego se ve y finalmente persigue" (Capitulo 3).
# Ancho de 2.20 m coincide con "PASILLOS: Secundario minimo: 2.20 m"
# de la guia de dimensiones.
#
# Este blockout es SOLO el segmento recto en su estado normal: piso +
# 2 paredes laterales, SIN tapas en los extremos (abierto en ambos
# lados a proposito) para que en Unreal se pueda repetir/alargar o
# armar el efecto de "pasillo infinito" con Level Streaming o un
# truco de teletransporte entre segmentos, en vez de modelar el efecto
# paranormal como geometria fija. Origen local propio, centrado en el
# piso a la mitad del largo.

CORRIDOR_W = 2.20
CORRIDOR_LEN = 15.0
FLOOR_THICK = 0.20
WALL_THICK = 0.20
WALL_H = 4.0

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


half_w = CORRIDOR_W / 2.0

add_box("Floor", CORRIDOR_W, CORRIDOR_LEN, FLOOR_THICK, (0.0, 0.0, -FLOOR_THICK / 2.0))
add_box("Wall_Left", WALL_THICK, CORRIDOR_LEN, WALL_H,
        (-half_w + WALL_THICK / 2.0, 0.0, WALL_H / 2.0))
add_box("Wall_Right", WALL_THICK, CORRIDOR_LEN, WALL_H,
        (half_w - WALL_THICK / 2.0, 0.0, WALL_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_CorridorParanormalBlockout_Educacion_A"
mesh_obj.data.name = "SM_CorridorParanormalBlockout_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Floor_CorridorParanormalBlockout")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.50, 0.48, 0.46, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.65

mat_wall = bpy.data.materials.new(name="M_Wall_CorridorParanormalBlockout")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.75, 0.74, 0.72, 1.0)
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
col_floor.name = "UCX_SM_CorridorParanormalBlockout_Educacion_A_00"
col_floor.scale = (CORRIDOR_W, CORRIDOR_LEN, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_floor.display_type = 'WIRE'
col_floor.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_CorridorParanormalBlockout_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
