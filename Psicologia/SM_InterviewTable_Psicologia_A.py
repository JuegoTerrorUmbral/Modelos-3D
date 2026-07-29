import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de entrevistas, sala de Entrevistas (Psicologia). Capitulo 9:
# "Pruebas: preguntas sobre hechos recientes". Mesa pequeña con una
# carpeta/documentos encima. Las sillas reutilizan SM_Chair_LibraryGuard_A
# (no se duplican). Pivote en el piso, centrado.

TOP_W = 1.20
TOP_D = 0.75
TOP_THICK = 0.04
TABLE_H = 0.75
LEG_SIZE = 0.05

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
half_w = TOP_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TOP_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

folder_z = TABLE_H + 0.01
add_box("FolderStack", 0.28, 0.22, 0.02, (0.15, 0.0, folder_z), paper_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
table_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
table_obj.select_set(True)
paper_parts[0].select_set(True)
bpy.context.view_layer.objects.active = table_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_InterviewTable_Psicologia_A"
mesh_obj.data.name = "SM_InterviewTable_Psicologia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_InterviewTable")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.4, 0.28, 0.18, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mat_paper = bpy.data.materials.new(name="M_Paper_InterviewFolder")
mat_paper.use_nodes = True
bsdf_p = mat_paper.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.75, 0.55, 0.35, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_paper)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    if cz > TABLE_H + 0.001 and abs(cx - 0.15) < 0.16:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_InterviewTable_Psicologia_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Psicologia\\SM_InterviewTable_Psicologia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
