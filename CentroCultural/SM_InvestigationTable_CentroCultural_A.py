import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de investigacion, Sala de Investigacion (Centro Cultural). Prop
# narrativo central del Dia 4: "Mesa de investigacion: Biblioteca,
# Generales, Educacion, Ingenieria, Ciencias, Medicina, Psicologia,
# Informatica/Auditorio" (los Ocho Nodos). 8 pilas de documentos/fotos
# distribuidas sobre una mesa grande, una por nodo; las etiquetas de
# texto son contenido de arte final (M_PLACEHOLDER_). Pivote en el
# piso, centrado.

TOP_W = 3.2
TOP_D = 1.4
TOP_THICK = 0.05
TABLE_H = 0.75
LEG_SIZE = 0.08
N_NODES = 8

parts = []
paper_parts = []
tab_parts = []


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

pile_spacing = (TOP_W - 0.4) / (N_NODES - 1)
pile_z = TABLE_H + 0.01
for i in range(N_NODES):
    px = -TOP_W / 2.0 + 0.2 + pile_spacing * i
    py = -0.2 if i % 2 == 0 else 0.2
    add_box("DocPile_{:02d}".format(i), 0.25, 0.18, 0.03, (px, py, pile_z), paper_parts)
    add_box("FolderTab_{:02d}".format(i), 0.08, 0.02, 0.015, (px - 0.07, py - 0.1, pile_z + 0.015 + 0.0075), tab_parts)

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
for p in tab_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = tab_parts[0]
bpy.ops.object.join()
tab_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
table_obj.select_set(True)
paper_obj.select_set(True)
tab_obj.select_set(True)
bpy.context.view_layer.objects.active = table_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_InvestigationTable_CentroCultural_A"
mesh_obj.data.name = "SM_InvestigationTable_CentroCultural_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_InvestigationTable")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.35, 0.24, 0.15, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mat_paper = bpy.data.materials.new(name="M_Paper_InvestigationDocPile")
mat_paper.use_nodes = True
bsdf_p = mat_paper.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.82, 0.79, 0.68, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.75

mat_tab = bpy.data.materials.new(name="M_PLACEHOLDER_InvestigationFolderTab")
mat_tab.use_nodes = True
bsdf_t = mat_tab.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.75, 0.35, 0.15, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_paper)
mesh_obj.data.materials.append(mat_tab)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > pile_z + 0.02:
        poly.material_index = 2
    elif cz > TABLE_H + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_InvestigationTable_CentroCultural_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\CentroCultural\\SM_InvestigationTable_CentroCultural_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
