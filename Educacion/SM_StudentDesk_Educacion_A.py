import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Pupitre simple + silla del aula de Educacion (FUR-EDU-002).
# A diferencia del pupitre de Generales (FUR-GEN-003, reservado para
# modelado a mano por el usuario tras 13 intentos fallidos con un
# diseno de paleta giratoria tipo tablet-arm), este es un pupitre
# convencional: mesa simple + silla de 4 patas, sin brazo en voladizo,
# para evitar por completo el problema que hizo fallar ese diseno.
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion
# "SILLA DE ESTUDIANTE".) Modulo repetible.

DESK_W = 0.60
DESK_D = 0.45
DESK_H = 0.75
TOP_THICK = 0.03
LEG_SIZE = 0.04

CHAIR_SEAT_W = 0.42
CHAIR_SEAT_D = 0.42
CHAIR_SEAT_H = 0.45
CHAIR_BACK_H = 0.40

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("DeskTop", DESK_W, DESK_D, TOP_THICK, (0.0, 0.0, DESK_H - TOP_THICK / 2.0), parts)
half_w = DESK_W / 2.0 - LEG_SIZE / 2.0 - 0.02
half_d = DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.02
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add_box("DeskLeg_{}_{}".format(sx, sy), LEG_SIZE, LEG_SIZE, DESK_H - TOP_THICK,
            (sx * half_w, sy * half_d, (DESK_H - TOP_THICK) / 2.0), parts)

# --- silla, armada aparte y reposicionada detras del pupitre ---
chair_parts = []
add_box("ChairSeat", CHAIR_SEAT_W, CHAIR_SEAT_D, 0.05, (0.0, 0.0, CHAIR_SEAT_H), chair_parts)
add_box("ChairBack", CHAIR_SEAT_W, 0.04, CHAIR_BACK_H,
        (0.0, -CHAIR_SEAT_D / 2.0 + 0.02, CHAIR_SEAT_H + CHAIR_BACK_H / 2.0), chair_parts)
half_cw = CHAIR_SEAT_W / 2.0 - 0.04
half_cd = CHAIR_SEAT_D / 2.0 - 0.04
for j, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
    add_box("ChairLeg_{}".format(j), 0.04, 0.04, CHAIR_SEAT_H,
            (sx * half_cw, sy * half_cd, CHAIR_SEAT_H / 2.0), chair_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in chair_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = chair_parts[0]
bpy.ops.object.join()
chair = bpy.context.active_object
chair.name = "Chair"

chair_y = DESK_D / 2.0 + 0.35
chair.rotation_euler[2] = math.radians(180.0)
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
chair.location = (0.0, chair_y, 0.0)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
parts.append(chair)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_StudentDesk_Educacion_A"
mesh_obj.data.name = "SM_StudentDesk_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new(name="M_Wood_StudentDeskEdu")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.60, 0.55, 0.45, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.2, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_StudentDesk_Educacion_A_00"
collision_obj.scale = (DESK_W, DESK_D + 0.9, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_StudentDesk_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
