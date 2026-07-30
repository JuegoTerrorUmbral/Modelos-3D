import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Cartel de pie, Sala del Auditorio Central. Prop narrativo del
# Capitulo 12: "Carteles muestran decisiones del jugador" (el texto es
# contenido dinamico/de arte final, aqui solo el soporte y el panel en
# blanco). Panel rectangular sobre poste central con base. Pivote en
# el piso, centrado.

BASE_W = 0.5
BASE_D = 0.35
BASE_H = 0.03
POLE_H = 1.3
PANEL_W = 0.7
PANEL_H = 0.5
PANEL_THICK = 0.03

parts = []
board_parts = []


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


add_box("Base", BASE_W, BASE_D, BASE_H, (0.0, 0.0, BASE_H / 2.0), parts)
add_cyl("Pole", 0.03, POLE_H, (0.0, 0.0, BASE_H + POLE_H / 2.0), parts)

panel_z = BASE_H + POLE_H + PANEL_H / 2.0 - 0.1
add_box("PanelFrame", PANEL_W, PANEL_THICK, PANEL_H, (0.0, 0.0, panel_z), parts)
add_box("PanelFace", PANEL_W - 0.04, 0.01, PANEL_H - 0.04, (0.0, -PANEL_THICK / 2.0 - 0.005, panel_z), board_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
board_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_DecisionSign_AuditorioCentral_A"
mesh_obj.data.name = "SM_DecisionSign_AuditorioCentral_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_DecisionSignFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.2, 0.2, 0.21, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5
    bsdf_fr.inputs["Metallic"].default_value = 0.4

mat_face = bpy.data.materials.new(name="M_PLACEHOLDER_DecisionSignFace")
mat_face.use_nodes = True
bsdf_fc = mat_face.node_tree.nodes.get("Principled BSDF")
if bsdf_fc:
    bsdf_fc.inputs["Base Color"].default_value = (0.92, 0.92, 0.9, 1.0)
    bsdf_fc.inputs["Roughness"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_face)

mesh = mesh_obj.data
face_max_y = -PANEL_THICK / 2.0
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < face_max_y and cz > BASE_H + 0.1:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (BASE_H + POLE_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_DecisionSign_AuditorioCentral_A_00"
collision_obj.scale = (PANEL_W, BASE_D, BASE_H + POLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\AuditorioCentral\\SM_DecisionSign_AuditorioCentral_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
