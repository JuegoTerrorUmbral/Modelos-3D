import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de siembra del Invernadero (Ciencias). Banco de trabajo metalico
# con 5 macetas y plantas encima, en linea con el sistema de tuberias
# (SM_PipeSystem_Ciencias_A) del Capitulo 6. Pivote en el piso, centrado.

TABLE_W = 2.2
TABLE_D = 0.7
TABLE_H = 0.80
TOP_THICK = 0.04
LEG_SIZE = 0.05
N_POTS = 5
POT_R = 0.11
POT_H = 0.16

parts = []
pot_parts = []
plant_parts = []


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
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


def add_sphere(name, radius, loc, target_list, scale=(1.0, 1.0, 1.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


top_z = TABLE_H - TOP_THICK / 2.0
add_box("Top", TABLE_W, TABLE_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = TABLE_H - TOP_THICK
half_w = TABLE_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TABLE_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

spacing = TABLE_W / (N_POTS + 1)
for i in range(N_POTS):
    pot_x = -TABLE_W / 2.0 + spacing * (i + 1)
    pot_z = TABLE_H + POT_H / 2.0
    add_cyl("Pot_{:02d}".format(i), POT_R, POT_H, (pot_x, 0.0, pot_z), pot_parts)
    plant_z = TABLE_H + POT_H + 0.10
    add_sphere("Plant_{:02d}".format(i), 0.13, (pot_x, 0.0, plant_z), plant_parts,
               scale=(1.0, 1.0, 1.3))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
table_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in pot_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = pot_parts[0]
bpy.ops.object.join()
pot_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in plant_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = plant_parts[0]
bpy.ops.object.join()
plant_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
table_obj.select_set(True)
pot_obj.select_set(True)
plant_obj.select_set(True)
bpy.context.view_layer.objects.active = table_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_GreenhouseTable_Ciencias_A"
mesh_obj.data.name = "SM_GreenhouseTable_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_table = bpy.data.materials.new(name="M_Metal_GreenhouseTable")
mat_table.use_nodes = True
bsdf_t = mat_table.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.4, 0.42, 0.4, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.6
    bsdf_t.inputs["Metallic"].default_value = 0.5

mat_pot = bpy.data.materials.new(name="M_Terracotta_Pot")
mat_pot.use_nodes = True
bsdf_p = mat_pot.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.6, 0.35, 0.22, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.75

mat_plant = bpy.data.materials.new(name="M_Green_Plant")
mat_plant.use_nodes = True
bsdf_pl = mat_plant.node_tree.nodes.get("Principled BSDF")
if bsdf_pl:
    bsdf_pl.inputs["Base Color"].default_value = (0.15, 0.42, 0.15, 1.0)
    bsdf_pl.inputs["Roughness"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_table)
mesh_obj.data.materials.append(mat_pot)
mesh_obj.data.materials.append(mat_plant)

mesh = mesh_obj.data
plant_min_z = TABLE_H + POT_H + 0.001
pot_min_z = TABLE_H - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > plant_min_z:
        poly.material_index = 2
    elif cz > pot_min_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_GreenhouseTable_Ciencias_A_00"
collision_obj.scale = (TABLE_W, TABLE_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_GreenhouseTable_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
