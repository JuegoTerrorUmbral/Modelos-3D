import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Piso marcado de la cancha del Gimnasio (PRP-GYM-004): 40 x 20 m.
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion
# 10.15: "Cancha: 40 x 20 m".) No es un cuarto con puerta propia, es
# una marca de piso DENTRO de la nave principal del Gimnasio
# (ARC-GYM-001): piso + borde de linea de cancha. Pivote en el piso,
# centrado, para colocarse dentro de esa nave.

CANCHA_W = 40.0
CANCHA_D = 20.0
FLOOR_THICK = 0.05
LINE_THICK = 0.08
LINE_WIDTH = 0.10

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Floor", CANCHA_W, CANCHA_D, FLOOR_THICK, (0.0, 0.0, FLOOR_THICK / 2.0), parts)

line_z = FLOOR_THICK + LINE_THICK / 2.0
half_w = CANCHA_W / 2.0
half_d = CANCHA_D / 2.0
add_box("Line_Front", CANCHA_W, LINE_WIDTH, LINE_THICK, (0.0, -half_d + LINE_WIDTH / 2.0, line_z), parts)
add_box("Line_Back", CANCHA_W, LINE_WIDTH, LINE_THICK, (0.0, half_d - LINE_WIDTH / 2.0, line_z), parts)
add_box("Line_Left", LINE_WIDTH, CANCHA_D, LINE_THICK, (-half_w + LINE_WIDTH / 2.0, 0.0, line_z), parts)
add_box("Line_Right", LINE_WIDTH, CANCHA_D, LINE_THICK, (half_w - LINE_WIDTH / 2.0, 0.0, line_z), parts)
add_box("Line_Center", LINE_WIDTH, CANCHA_D, LINE_THICK, (0.0, 0.0, line_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_CanchaFloor_Gimnasio_A"
mesh_obj.data.name = "SM_CanchaFloor_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_floor = bpy.data.materials.new(name="M_Wood_CanchaFloor")
mat_floor.use_nodes = True
bsdf_f = mat_floor.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.65, 0.45, 0.25, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.4

mat_line = bpy.data.materials.new(name="M_Paint_CanchaLine")
mat_line.use_nodes = True
bsdf_l = mat_line.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.9, 0.9, 0.85, 1.0)
    bsdf_l.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_floor)
mesh_obj.data.materials.append(mat_line)

mesh = mesh_obj.data
line_min_z = FLOOR_THICK - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > line_min_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_CanchaFloor_Gimnasio_A_00"
collision_obj.scale = (CANCHA_W, CANCHA_D, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_CanchaFloor_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
