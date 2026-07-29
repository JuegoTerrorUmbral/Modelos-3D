import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de laboratorio de Medicina, con bandeja de tubos de muestra
# (Capitulo 8: "Revisar muestras" en Dia 3, y ambiente general de
# laboratorios de Medicina). (Guia_Dimensiones seccion 7: mesa de
# laboratorio 1.50-2.40 m ancho, 0.75-1.20 m profundidad, 0.85-0.95 m
# alto.) Pivote en el piso, centrado.

TOP_W = 1.8
TOP_D = 0.8
TOP_THICK = 0.05
TABLE_H = 0.90
LEG_SIZE = 0.06
N_TUBES = 6

parts = []
tube_parts = []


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


top_z = TABLE_H - TOP_THICK / 2.0
add_box("Top", TOP_W, TOP_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = TABLE_H - TOP_THICK
half_w = TOP_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TOP_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

tray_x = TOP_W / 2.0 - 0.35
add_box("Tray", 0.5, 0.25, 0.02, (tray_x, 0.0, TABLE_H + 0.01), parts)

tube_spacing = 0.45 / (N_TUBES - 1)
for i in range(N_TUBES):
    tube_x = tray_x - 0.22 + tube_spacing * i
    tube_z = TABLE_H + 0.02 + 0.07
    add_cyl("Tube_{:02d}".format(i), 0.012, 0.14, (tube_x, 0.0, tube_z), tube_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in tube_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = tube_parts[0]
bpy.ops.object.join()
tube_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
tube_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_LabTable_Medicina_A"
mesh_obj.data.name = "SM_LabTable_Medicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_LabTableMedicinaFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.85, 0.86, 0.87, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.35
    bsdf_fr.inputs["Metallic"].default_value = 0.6

mat_tube = bpy.data.materials.new(name="M_Glass_SampleTube")
mat_tube.use_nodes = True
bsdf_t = mat_tube.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.7, 0.15, 0.15, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.2
    if "Transmission Weight" in bsdf_t.inputs:
        bsdf_t.inputs["Transmission Weight"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_tube)

mesh = mesh_obj.data
tube_min_z = TABLE_H + 0.03
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    if cz > tube_min_z and abs(cx - tray_x) < 0.28:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_LabTable_Medicina_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_LabTable_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
