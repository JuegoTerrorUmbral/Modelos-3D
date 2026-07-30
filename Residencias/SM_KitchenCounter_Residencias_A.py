import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mueble de cocina comun con estufa de 2 hornillas, Cocina (Residencias).
# Modulo repetible. Pivote en el piso, centrado en el frente.

W = 2.0
D = 0.6
H = 0.9
TOP_THICK = 0.04

parts = []
burner_parts = []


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


top_z = H - TOP_THICK / 2.0
add_box("Cabinet", W, D, H, (0.0, 0.0, H / 2.0), parts)
add_box("Countertop", W, D, TOP_THICK, (0.0, 0.0, top_z), parts)

for bx in (-0.4, 0.4):
    add_cyl("Burner_{}".format(bx), 0.15, 0.01, (bx, 0.0, H + 0.005), burner_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in burner_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = burner_parts[0]
bpy.ops.object.join()
burner_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
burner_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_KitchenCounter_Residencias_A"
mesh_obj.data.name = "SM_KitchenCounter_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_cabinet = bpy.data.materials.new(name="M_Wood_KitchenCabinet")
mat_cabinet.use_nodes = True
bsdf_c = mat_cabinet.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.75, 0.72, 0.65, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.5

mat_burner = bpy.data.materials.new(name="M_Metal_KitchenBurner")
mat_burner.use_nodes = True
bsdf_b = mat_burner.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.1, 0.1, 0.1, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.4
    bsdf_b.inputs["Metallic"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_cabinet)
mesh_obj.data.materials.append(mat_burner)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    if cz > H + 0.001 and (abs(cx - (-0.4)) < 0.16 or abs(cx - 0.4) < 0.16):
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_KitchenCounter_Residencias_A_00"
collision_obj.scale = (W, D, H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_KitchenCounter_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
