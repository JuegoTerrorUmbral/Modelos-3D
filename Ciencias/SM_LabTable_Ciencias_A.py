import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de laboratorio de Ciencias (mobiliario generico repetible para
# Fisica, Optica, Quimica y Biologia). (Guia_Dimensiones seccion 7:
# "Mesa de laboratorio: 1.50 a 2.40 m de ancho; 0.75 a 1.20 m de
# profundidad; 0.85 a 0.95 m de alto".) Incluye un lavabo empotrado y
# un grifo en forma de L en un extremo (fijo, no es pieza movil).

TOP_W = 1.8
TOP_D = 0.8
TOP_THICK = 0.05
TABLE_H = 0.90
LEG_SIZE = 0.06

SINK_W = 0.35
SINK_D = 0.30
SINK_DEPTH = 0.08

parts = []
sink_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


top_z = TABLE_H - TOP_THICK / 2.0
add_box("Top", TOP_W, TOP_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = TABLE_H - TOP_THICK
leg_z = leg_h / 2.0
half_w = TOP_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TOP_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_z), parts)

sink_x = -TOP_W / 2.0 + SINK_W / 2.0 + 0.15
sink_top_z = TABLE_H - SINK_DEPTH / 2.0 + TOP_THICK / 2.0
add_box("SinkBasin", SINK_W, SINK_D, SINK_DEPTH,
        (sink_x, 0.0, TABLE_H - SINK_DEPTH / 2.0 + 0.005), sink_parts)

faucet_base_z = TABLE_H + 0.02
add_cyl("FaucetPost", 0.015, 0.20, (sink_x, -SINK_D / 2.0 + 0.03, faucet_base_z + 0.10), sink_parts)
add_cyl("FaucetSpout", 0.012, 0.15, (sink_x, -0.03, faucet_base_z + 0.20), sink_parts,
        rot=(0.0, 1.5708, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

bpy.ops.object.select_all(action='DESELECT')
for p in sink_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = sink_parts[0]
bpy.ops.object.join()

table_obj = bpy.data.objects["Top"]
sink_obj = sink_parts[0]

bpy.ops.object.select_all(action='DESELECT')
table_obj.select_set(True)
sink_obj.select_set(True)
bpy.context.view_layer.objects.active = table_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_LabTable_Ciencias_A"
mesh_obj.data.name = "SM_LabTable_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_LabTableFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.4
    bsdf_fr.inputs["Metallic"].default_value = 0.8

mat_top = bpy.data.materials.new(name="M_Resin_LabTableTop")
mat_top.use_nodes = True
bsdf_t = mat_top.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.20, 0.22, 0.22, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.3

mat_sink = bpy.data.materials.new(name="M_Metal_LabTableSink")
mat_sink.use_nodes = True
bsdf_s = mat_sink.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.25
    bsdf_s.inputs["Metallic"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_top)
mesh_obj.data.materials.append(mat_sink)

mesh = mesh_obj.data
sink_min_x = sink_x - SINK_W / 2.0 - 0.02
sink_max_x = sink_x + SINK_W / 2.0 + 0.02
top_min_z = top_z - TOP_THICK / 2.0 - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cz > TABLE_H - 0.001 and sink_min_x < cx < sink_max_x:
        poly.material_index = 2
    elif cz >= top_min_z:
        poly.material_index = 1
    else:
        poly.material_index = 0

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_LabTable_Ciencias_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_LabTable_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
