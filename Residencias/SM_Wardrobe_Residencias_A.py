import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Armario, Residencias. (Guia_Dimensiones seccion 9: "Armario: 0.90 a
# 1.20 m de ancho; 0.55 a 0.65 m de profundidad; 1.90 a 2.20 m de
# alto".) Cuerpo con 2 puertas marcadas por una linea central. Modulo
# repetible. Pivote en el piso, centrado en el frente.

W = 1.0
D = 0.6
H = 2.0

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


add_box("Body", W, D, H, (0.0, 0.0, H / 2.0), parts)
add_box("DoorSplitLine", 0.01, 0.02, H - 0.1, (0.0, -D / 2.0 - 0.01, H / 2.0), door_parts)
for hx in (-0.15, 0.15):
    add_box("Handle_{}".format(hx), 0.02, 0.03, 0.15, (hx, -D / 2.0 - 0.015, H * 0.5), door_parts)

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
body_obj = parts[0]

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
mesh_obj.name = "SM_Wardrobe_Residencias_A"
mesh_obj.data.name = "SM_Wardrobe_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_WardrobeBody")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.45, 0.32, 0.2, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mat_handle = bpy.data.materials.new(name="M_Metal_WardrobeHandle")
mat_handle.use_nodes = True
bsdf_h = mat_handle.node_tree.nodes.get("Principled BSDF")
if bsdf_h:
    bsdf_h.inputs["Base Color"].default_value = (0.7, 0.7, 0.72, 1.0)
    bsdf_h.inputs["Roughness"].default_value = 0.3
    bsdf_h.inputs["Metallic"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_handle)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < -D / 2.0 - 0.002:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Wardrobe_Residencias_A_00"
collision_obj.scale = (W, D, H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_Wardrobe_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
