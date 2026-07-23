import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Pizarra del aula (PRP-GEN-002), aula de Estudios Generales.
# Donde escribe el Profesor sin rostro sin tocarla (seccion 7.5 del guion).
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion 7:
# "PIZARRA: ancho 2.40-4.80 m, alto 1.20-1.50 m, borde inferior 0.80-1.00 m
# sobre el piso". Se eligio 3.60 x 1.40 m, borde inferior a 0.90 m.)
# Pivote en el piso, centrado en el ancho, contra la pared (Y=0 = cara
# trasera del marco), para facilitar el montaje contra una pared en Unreal.

BOARD_W = 3.60
BOARD_H = 1.40
BOTTOM_Z = 0.90

FRAME_MARGIN = 0.05
FRAME_DEPTH = 0.05
BOARD_DEPTH = 0.02
TRAY_W = BOARD_W
TRAY_D = 0.08
TRAY_H = 0.04

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


frame_w = BOARD_W + FRAME_MARGIN * 2.0
frame_h = BOARD_H + FRAME_MARGIN * 2.0
center_z = BOTTOM_Z + frame_h / 2.0

add_box("Frame", frame_w, FRAME_DEPTH, frame_h, (0.0, FRAME_DEPTH / 2.0, center_z))
add_box("Board", BOARD_W, BOARD_DEPTH, BOARD_H,
        (0.0, FRAME_DEPTH + BOARD_DEPTH / 2.0, BOTTOM_Z + BOARD_H / 2.0))
add_box("ChalkTray", TRAY_W, TRAY_D, TRAY_H,
        (0.0, FRAME_DEPTH / 2.0 + TRAY_D / 2.0, BOTTOM_Z - TRAY_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Blackboard_Aula_A"
mesh_obj.data.name = "SM_Blackboard_Aula_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Wood_Dark_BlackboardFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.20, 0.13, 0.08, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.6

mat_board = bpy.data.materials.new(name="M_Chalkboard_Green")
mat_board.use_nodes = True
bsdf_bd = mat_board.node_tree.nodes.get("Principled BSDF")
if bsdf_bd:
    bsdf_bd.inputs["Base Color"].default_value = (0.05, 0.20, 0.10, 1.0)
    bsdf_bd.inputs["Roughness"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_board)

mesh = mesh_obj.data
board_min_y = FRAME_DEPTH + 0.002
board_max_y = FRAME_DEPTH + BOARD_DEPTH + 0.002
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if board_min_y < cy < board_max_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, FRAME_DEPTH / 2.0, center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Blackboard_Aula_A_00"
collision_obj.scale = (frame_w, FRAME_DEPTH, frame_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_Blackboard_Aula_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
