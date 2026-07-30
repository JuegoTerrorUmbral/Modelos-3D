import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Cuadro de pared, Galeria (Artes). Marco (4 franjas) + lienzo con
# color placeholder (el contenido de arte final del cuadro es una
# textura pendiente). Modulo repetible. Pivote en el piso, centrado en
# el frente del marco.

FRAME_W = 0.9
FRAME_H = 1.2
FRAME_BORDER = 0.06
FRAME_THICK = 0.05
CANVAS_THICK = 0.015
BOTTOM_Z = 1.2

parts = []
canvas_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


center_z = BOTTOM_Z + FRAME_H / 2.0
inner_w = FRAME_W - FRAME_BORDER * 2.0
inner_h = FRAME_H - FRAME_BORDER * 2.0

add_box("Frame_Top", FRAME_W, FRAME_THICK, FRAME_BORDER,
        (0.0, 0.0, center_z + inner_h / 2.0 + FRAME_BORDER / 2.0), parts)
add_box("Frame_Bottom", FRAME_W, FRAME_THICK, FRAME_BORDER,
        (0.0, 0.0, center_z - inner_h / 2.0 - FRAME_BORDER / 2.0), parts)
add_box("Frame_Left", FRAME_BORDER, FRAME_THICK, inner_h,
        (-inner_w / 2.0 - FRAME_BORDER / 2.0, 0.0, center_z), parts)
add_box("Frame_Right", FRAME_BORDER, FRAME_THICK, inner_h,
        (inner_w / 2.0 + FRAME_BORDER / 2.0, 0.0, center_z), parts)

canvas_y = -FRAME_THICK / 2.0 + CANVAS_THICK / 2.0 + 0.002
add_box("Canvas", inner_w, CANVAS_THICK, inner_h, (0.0, canvas_y, center_z), canvas_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
canvas_parts[0].select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Painting_Artes_A"
mesh_obj.data.name = "SM_Painting_Artes_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Wood_PaintingFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.3, 0.2, 0.1, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5

mat_canvas = bpy.data.materials.new(name="M_PLACEHOLDER_PaintingCanvas")
mat_canvas.use_nodes = True
bsdf_c = mat_canvas.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.55, 0.5, 0.35, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_canvas)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx) < inner_w / 2.0 - 0.001 and abs(cz - center_z) < inner_h / 2.0 - 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Painting_Artes_A_00"
collision_obj.scale = (FRAME_W, FRAME_THICK + 0.05, FRAME_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Artes\\SM_Painting_Artes_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
