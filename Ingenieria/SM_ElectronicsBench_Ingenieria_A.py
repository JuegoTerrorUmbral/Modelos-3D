import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de electronica del laboratorio de electronica de Ingenieria
# (FUR-ING-005). Mesa + "osciloscopio" (caja con pantalla, placeholder
# de arte) + soporte de cautin. Modulo repetible para la sala de
# 14x18 m.

TABLE_W = 1.80
TABLE_D = 0.70
TABLE_H = 0.80
TOP_THICK = 0.04
LEG_SIZE = 0.05

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


def add_cyl(name, radius, depth, loc):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    parts.append(obj)
    return obj


add_box("Top", TABLE_W, TABLE_D, TOP_THICK, (0.0, 0.0, TABLE_H - TOP_THICK / 2.0))
half_w = TABLE_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TABLE_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add_box("Leg_{}_{}".format(sx, sy), LEG_SIZE, LEG_SIZE, TABLE_H - TOP_THICK,
            (sx * half_w, sy * half_d, (TABLE_H - TOP_THICK) / 2.0))

# "osciloscopio": caja con pantalla
scope_x = -TABLE_W * 0.28
add_box("ScopeBody", 0.28, 0.24, 0.22, (scope_x, -0.15, TABLE_H + 0.11))
add_box("ScopeScreen", 0.18, 0.01, 0.14, (scope_x, -0.15 - 0.125, TABLE_H + 0.13))

# soporte de cautin (soldering iron holder)
holder_x = TABLE_W * 0.2
add_cyl("SolderHolderBase", 0.05, 0.02, (holder_x, 0.1, TABLE_H + 0.01))
holder = add_cyl("SolderHolder", 0.015, 0.15, (holder_x, 0.1, TABLE_H + 0.09))
holder.rotation_euler[0] = 0.5

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ElectronicsBench_Ingenieria_A"
mesh_obj.data.name = "SM_ElectronicsBench_Ingenieria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_table = bpy.data.materials.new(name="M_Metal_ElectronicsBench")
mat_table.use_nodes = True
bsdf_tb = mat_table.node_tree.nodes.get("Principled BSDF")
if bsdf_tb:
    bsdf_tb.inputs["Base Color"].default_value = (0.60, 0.60, 0.58, 1.0)
    bsdf_tb.inputs["Roughness"].default_value = 0.45
    if "Metallic" in bsdf_tb.inputs:
        bsdf_tb.inputs["Metallic"].default_value = 0.3

mat_screen = bpy.data.materials.new(name="M_PLACEHOLDER_ScopeScreen")
mat_screen.use_nodes = True
bsdf_sc = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_sc:
    bsdf_sc.inputs["Base Color"].default_value = (0.85, 0.20, 0.75, 1.0)
    bsdf_sc.inputs["Roughness"].default_value = 0.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_table)
mesh_obj.data.materials.append(mat_screen)

# limite estrictamente detras de la cara trasera del ScopeBody (que
# esta en y=-0.15-0.12=-0.27), para no capturarla por coincidencia
# numerica y solo pintar la pantalla, mas atras.
screen_min_y = -0.15 - 0.12 - 0.005
mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < screen_min_y and abs(cx - scope_x) < 0.1 and cz > TABLE_H:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ElectronicsBench_Ingenieria_A_00"
collision_obj.scale = (TABLE_W, TABLE_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_ElectronicsBench_Ingenieria_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
