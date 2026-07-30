import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de reuniones de la sala del Consejo (Derecho). Mesa larga con
# panel central (documentos/actas). Las sillas reutilizan
# SM_Chair_LibraryGuard_A (no se duplican). Pivote en el piso, centrado.

TOP_W = 3.0
TOP_D = 1.2
TOP_THICK = 0.05
TABLE_H = 0.75
LEG_SIZE = 0.08

parts = []
paper_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


top_z = TABLE_H - TOP_THICK / 2.0
add_box("Top", TOP_W, TOP_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = TABLE_H - TOP_THICK
half_w = TOP_W / 2.0 - LEG_SIZE / 2.0 - 0.1
half_d = TOP_D / 2.0 - LEG_SIZE / 2.0 - 0.1
for lx in (-half_w, 0.0, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

for i in range(4):
    fx = -TOP_W / 2.0 + 0.4 + i * ((TOP_W - 0.8) / 3.0)
    add_box("FolderStack_{:02d}".format(i), 0.25, 0.2, 0.02, (fx, 0.0, TABLE_H + 0.01), paper_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
table_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in paper_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = paper_parts[0]
bpy.ops.object.join()
paper_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
table_obj.select_set(True)
paper_obj.select_set(True)
bpy.context.view_layer.objects.active = table_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_CouncilTable_Derecho_A"
mesh_obj.data.name = "SM_CouncilTable_Derecho_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_CouncilTable")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.32, 0.2, 0.12, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mat_paper = bpy.data.materials.new(name="M_Paper_CouncilFolder")
mat_paper.use_nodes = True
bsdf_p = mat_paper.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.78, 0.6, 0.4, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_paper)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > TABLE_H + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_CouncilTable_Derecho_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Derecho\\SM_CouncilTable_Derecho_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
