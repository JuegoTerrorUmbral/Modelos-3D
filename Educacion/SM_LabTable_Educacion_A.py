import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de laboratorio + 2 banquitos, laboratorio pedagogico del
# edificio de Educacion (FUR-EDU-004). Modulo repetible para la sala
# de 10x12 m. (Guia_Dimensiones: "MESA DE LABORATORIO": ancho 1.50 a
# 2.40 m; se eligio 2.00 m.)

TABLE_W = 2.00
TABLE_D = 0.80
TABLE_H = 0.85
TOP_THICK = 0.05
LEG_SIZE = 0.06

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    target_list.append(obj)
    return obj


add_box("TableTop", TABLE_W, TABLE_D, TOP_THICK, (0.0, 0.0, TABLE_H - TOP_THICK / 2.0), parts)
half_w = TABLE_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TABLE_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add_box("Leg_{}_{}".format(sx, sy), LEG_SIZE, LEG_SIZE, TABLE_H - TOP_THICK,
            (sx * half_w, sy * half_d, (TABLE_H - TOP_THICK) / 2.0), parts)
shelf_z = (TABLE_H - TOP_THICK) * 0.35
add_box("LowerShelf", TABLE_W - 0.10, TABLE_D - 0.10, 0.02, (0.0, 0.0, shelf_z), parts)

stool_positions = [(-TABLE_W / 2.0 - 0.35, 0.0), (TABLE_W / 2.0 + 0.35, 0.0)]
for idx, (sx, sy) in enumerate(stool_positions):
    add_cyl("StoolSeat_{}".format(idx), 0.16, 0.04, (sx, sy, 0.55), parts)
    for ang_i in range(3):
        ang = math.radians(90 + ang_i * 120)
        lx = sx + 0.11 * math.cos(ang)
        ly = sy + 0.11 * math.sin(ang)
        add_cyl("StoolLeg_{}_{}".format(idx, ang_i), 0.015, 0.53, (lx, ly, 0.265), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_LabTable_Educacion_A"
mesh_obj.data.name = "SM_LabTable_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_table = bpy.data.materials.new(name="M_Metal_LabTableEdu")
mat_table.use_nodes = True
bsdf_tb = mat_table.node_tree.nodes.get("Principled BSDF")
if bsdf_tb:
    bsdf_tb.inputs["Base Color"].default_value = (0.65, 0.65, 0.62, 1.0)
    bsdf_tb.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_tb.inputs:
        bsdf_tb.inputs["Metallic"].default_value = 0.3

mat_stool = bpy.data.materials.new(name="M_Plastic_LabStoolEdu")
mat_stool.use_nodes = True
bsdf_st = mat_stool.node_tree.nodes.get("Principled BSDF")
if bsdf_st:
    bsdf_st.inputs["Base Color"].default_value = (0.15, 0.35, 0.55, 1.0)
    bsdf_st.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_table)
mesh_obj.data.materials.append(mat_stool)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    if abs(cx) > TABLE_W / 2.0 + 0.05:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_LabTable_Educacion_A_00"
collision_obj.scale = (TABLE_W, TABLE_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_LabTable_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
