import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Gabinete de quimicos de Quimica (Ciencias). (Guia_Dimensiones seccion
# 9: "Gabinete: 0.80 a 1.20 m de ancho; 0.40 a 0.60 m de profundidad;
# 1.80 a 2.20 m de alto".) Cuerpo cerrado con panel de advertencia
# amarillo en la puerta (contenido de peligro quimico). Pivote en el
# piso, centrado en el frente.

CAB_W = 1.0
CAB_D = 0.5
CAB_H = 2.0
DOOR_INSET = 0.02

parts = []
door_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Body", CAB_W, CAB_D, CAB_H, (0.0, 0.0, CAB_H / 2.0), parts)

door_w = CAB_W - 0.08
door_h = CAB_H - 0.08
add_box("DoorPanel", door_w, 0.02, door_h,
        (0.0, -CAB_D / 2.0 - DOOR_INSET, CAB_H / 2.0), door_parts)

warn_w = door_w * 0.5
warn_h = door_h * 0.25
add_box("WarningLabel", warn_w, 0.01, warn_h,
        (0.0, -CAB_D / 2.0 - DOOR_INSET - 0.015, CAB_H * 0.65), door_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in door_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = door_parts[0]
bpy.ops.object.join()
door_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
door_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ChemCabinet_Ciencias_A"
mesh_obj.data.name = "SM_ChemCabinet_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_ChemCabinetBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.65, 0.65, 0.68, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.5
    bsdf_b.inputs["Metallic"].default_value = 0.4

mat_warn = bpy.data.materials.new(name="M_Paint_ChemCabinetWarning")
mat_warn.use_nodes = True
bsdf_w = mat_warn.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.9, 0.75, 0.05, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_warn)

mesh = mesh_obj.data
warn_min_y = -CAB_D / 2.0 - DOOR_INSET - 0.02
warn_min_z = CAB_H * 0.65 - warn_h / 2.0 - 0.001
warn_max_z = CAB_H * 0.65 + warn_h / 2.0 + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < warn_min_y and warn_min_z < cz < warn_max_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, CAB_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ChemCabinet_Ciencias_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_ChemCabinet_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
