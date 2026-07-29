import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Banco del taller mecanico de Ingenieria (FUR-ING-002). Mismo diseno
# que SM_Workbench_Ingenieria_A.py, un poco mas profundo (0.95 m) para
# el contexto mecanico. Modulo repetible para el taller mecanico de
# 25x30 m.

TABLE_W = 2.40
TABLE_D = 0.95
TABLE_H = 0.85
TOP_THICK = 0.05
LEG_SIZE = 0.06
PEG_H = 1.10
PEG_THICK = 0.02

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


add_box("Top", TABLE_W, TABLE_D, TOP_THICK, (0.0, 0.0, TABLE_H - TOP_THICK / 2.0), parts)
half_w = TABLE_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TABLE_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add_box("Leg_{}_{}".format(sx, sy), LEG_SIZE, LEG_SIZE, TABLE_H - TOP_THICK,
            (sx * half_w, sy * half_d, (TABLE_H - TOP_THICK) / 2.0), parts)
shelf_z = (TABLE_H - TOP_THICK) * 0.30
add_box("LowerShelf", TABLE_W - 0.10, TABLE_D - 0.10, 0.02, (0.0, 0.0, shelf_z), parts)

peg_y = -TABLE_D / 2.0 + PEG_THICK / 2.0
add_box("Pegboard", TABLE_W, PEG_THICK, PEG_H, (0.0, peg_y, TABLE_H + PEG_H / 2.0), parts)
for i, px in enumerate((-TABLE_W * 0.3, 0.0, TABLE_W * 0.3)):
    add_cyl("ToolHook_{}".format(i), 0.01, 0.06, (px, peg_y - 0.03, TABLE_H + PEG_H * 0.6), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MechanicBench_Ingenieria_A"
mesh_obj.data.name = "SM_MechanicBench_Ingenieria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_MechanicBenchIng")
mat_wood.use_nodes = True
bsdf_wd = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_wd:
    bsdf_wd.inputs["Base Color"].default_value = (0.45, 0.33, 0.22, 1.0)
    bsdf_wd.inputs["Roughness"].default_value = 0.6

mat_peg = bpy.data.materials.new(name="M_Metal_MechanicBenchIng_Peg")
mat_peg.use_nodes = True
bsdf_pg = mat_peg.node_tree.nodes.get("Principled BSDF")
if bsdf_pg:
    bsdf_pg.inputs["Base Color"].default_value = (0.35, 0.34, 0.33, 1.0)
    bsdf_pg.inputs["Roughness"].default_value = 0.6
    if "Metallic" in bsdf_pg.inputs:
        bsdf_pg.inputs["Metallic"].default_value = 0.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_peg)

mesh = mesh_obj.data
peg_min_z = TABLE_H - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if cz > peg_min_z and cy < (peg_y + 0.05):
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MechanicBench_Ingenieria_A_00"
collision_obj.scale = (TABLE_W, TABLE_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_MechanicBench_Ingenieria_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
