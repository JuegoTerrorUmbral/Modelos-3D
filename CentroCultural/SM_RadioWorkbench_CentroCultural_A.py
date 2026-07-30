import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mesa de trabajo de radio, Sala de Investigacion (Centro Cultural).
# Reune los props de las actividades diurnas de "Reparar radios",
# "Construir luz ultravioleta", "Conseguir baterias" (Dia 2) y
# "Construir detector de interferencia", "Reparar un dispositivo de
# radio" (Dia 3): mesa + radio antigua + linterna UV + pila de
# baterias + detector portatil. Pivote en el piso, centrado.

TOP_W = 1.6
TOP_D = 0.7
TOP_THICK = 0.04
TABLE_H = 0.75
LEG_SIZE = 0.05

parts = []
device_parts = []
uv_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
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
half_w = TOP_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = TOP_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

# Radio antigua
radio_x = -0.5
radio_z = TABLE_H + 0.1
add_box("RadioBody", 0.35, 0.2, 0.2, (radio_x, 0.0, radio_z), parts)
add_box("RadioGrille", 0.15, 0.01, 0.15, (radio_x - 0.08, -0.1, radio_z), device_parts)
add_cyl("RadioDial", 0.03, 0.02, (radio_x + 0.1, -0.105, radio_z), device_parts, rot=(1.5708, 0.0, 0.0))
add_cyl("RadioAntenna", 0.005, 0.35, (radio_x + 0.12, 0.0, radio_z + 0.1 + 0.175), parts)

# Detector de interferencia (portatil)
det_x = 0.0
det_z = TABLE_H + 0.03
add_box("DetectorBody", 0.16, 0.1, 0.06, (det_x, 0.15, det_z), parts)
add_cyl("DetectorAntenna", 0.004, 0.15, (det_x + 0.05, 0.15, det_z + 0.03 + 0.075), parts)
add_box("DetectorDial", 0.08, 0.01, 0.04, (det_x - 0.02, 0.1, det_z + 0.02), device_parts)

# Baterias apiladas
for i in range(3):
    add_cyl("Battery_{:02d}".format(i), 0.014, 0.05, (0.35 + i * 0.035, 0.15, TABLE_H + 0.025), device_parts)

# Linterna UV
uv_x = 0.4
uv_z = TABLE_H + 0.025
add_cyl("UVFlashlightBody", 0.02, 0.2, (uv_x, -0.15, uv_z), parts, rot=(0.0, 1.5708, 0.0))
add_cyl("UVFlashlightTip", 0.018, 0.02, (uv_x - 0.11, -0.15, uv_z), uv_parts, rot=(0.0, 1.5708, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in device_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = device_parts[0]
bpy.ops.object.join()
device_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
uv_parts[0].select_set(True)
bpy.context.view_layer.objects.active = uv_parts[0]
uv_obj = uv_parts[0]

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
device_obj.select_set(True)
uv_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_RadioWorkbench_CentroCultural_A"
mesh_obj.data.name = "SM_RadioWorkbench_CentroCultural_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_RadioWorkbench")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.4, 0.28, 0.18, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.55

mat_device = bpy.data.materials.new(name="M_Metal_RadioWorkbenchDevices")
mat_device.use_nodes = True
bsdf_d = mat_device.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.4
    bsdf_d.inputs["Metallic"].default_value = 0.5

mat_uv = bpy.data.materials.new(name="M_Emit_UVFlashlightTip")
mat_uv.use_nodes = True
bsdf_u = mat_uv.node_tree.nodes.get("Principled BSDF")
if bsdf_u:
    bsdf_u.inputs["Base Color"].default_value = (0.4, 0.1, 0.8, 1.0)
    if "Emission Color" in bsdf_u.inputs:
        bsdf_u.inputs["Emission Color"].default_value = (0.5, 0.1, 0.9, 1.0)
        bsdf_u.inputs["Emission Strength"].default_value = 2.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_device)
mesh_obj.data.materials.append(mat_uv)

mesh = mesh_obj.data
uv_tip_x = uv_x - 0.11
uv_tip_y = -0.15
uv_tip_z = uv_z
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx - uv_tip_x) < 0.015 and abs(cy - uv_tip_y) < 0.03 and abs(cz - uv_tip_z) < 0.03:
        poly.material_index = 2
    elif cz > TABLE_H + 0.001:
        is_device = False
        for dev_x, dev_y, dev_z, rx, ry, rz in (
            (radio_x - 0.08, -0.1, radio_z, 0.09, 0.02, 0.09),
            (radio_x + 0.1, -0.105, radio_z, 0.05, 0.03, 0.05),
            (det_x - 0.02, 0.1, det_z + 0.02, 0.06, 0.02, 0.03),
        ):
            if abs(cx - dev_x) < rx and abs(cy - dev_y) < ry and abs(cz - dev_z) < rz:
                is_device = True
                break
        for i in range(3):
            bx = 0.35 + i * 0.035
            if abs(cx - bx) < 0.02 and abs(cy - 0.15) < 0.03 and cz > TABLE_H + 0.001:
                is_device = True
                break
        if is_device:
            poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, TABLE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_RadioWorkbench_CentroCultural_A_00"
collision_obj.scale = (TOP_W, TOP_D, TABLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\CentroCultural\\SM_RadioWorkbench_CentroCultural_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
