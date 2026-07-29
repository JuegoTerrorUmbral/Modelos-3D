import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Centrifuga de laboratorio, Medicina. Base rectangular + tapa
# cilindrica con indicador. Pivote en el piso (se coloca sobre
# SM_LabTable_Medicina_A u otras mesas).

BASE_W = 0.35
BASE_D = 0.35
BASE_H = 0.20
LID_R = 0.15
LID_H = 0.10

parts = []
light_parts = []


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
add_cyl("Lid", LID_R, LID_H, (0.0, 0.0, BASE_H + LID_H / 2.0), parts)
add_cyl("Indicator", 0.015, 0.01, (BASE_W / 2.0 - 0.05, -BASE_D / 2.0 + 0.05, BASE_H - 0.02), light_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
light_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Centrifuge_Medicina_A"
mesh_obj.data.name = "SM_Centrifuge_Medicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_CentrifugeBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.9, 0.9, 0.9, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.3

mat_light = bpy.data.materials.new(name="M_Emit_CentrifugeIndicator")
mat_light.use_nodes = True
bsdf_l = mat_light.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.1, 0.9, 0.2, 1.0)
    if "Emission Color" in bsdf_l.inputs:
        bsdf_l.inputs["Emission Color"].default_value = (0.1, 0.9, 0.2, 1.0)
        bsdf_l.inputs["Emission Strength"].default_value = 2.0

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_light)

mesh = mesh_obj.data
ind_x = BASE_W / 2.0 - 0.05
ind_y = -BASE_D / 2.0 + 0.05
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx - ind_x) < 0.02 and abs(cy - ind_y) < 0.02 and cz > BASE_H - 0.03:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (BASE_H + LID_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Centrifuge_Medicina_A_00"
collision_obj.scale = (BASE_W, BASE_D, BASE_H + LID_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_Centrifuge_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
