import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Escritorio de computadora, laboratorios de Informatica. Capitulo 10:
# "Rostros en monitores". (Guia_Dimensiones seccion 11: monitor 0.50-
# 0.65 m ancho, teclado 0.44x0.14x0.03 m, gabinete de computadora
# 0.20x0.45x0.45 m.) Pivote en el piso, centrado en el frente.

DESK_W = 1.2
DESK_D = 0.6
DESK_H = 0.75
TOP_THICK = 0.03
LEG_SIZE = 0.04

MONITOR_W = 0.55
MONITOR_H = 0.35
SCREEN_THICK = 0.03

parts = []
screen_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


top_z = DESK_H - TOP_THICK / 2.0
add_box("Top", DESK_W, DESK_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = DESK_H - TOP_THICK
half_w = DESK_W / 2.0 - LEG_SIZE / 2.0 - 0.04
half_d = DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.04
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

monitor_x = 0.0
monitor_z = DESK_H + MONITOR_H / 2.0 + 0.03
add_box("MonitorStand", 0.06, 0.06, 0.06, (monitor_x, DESK_D / 2.0 - 0.15, DESK_H + 0.03), parts)
add_box("MonitorBody", MONITOR_W, SCREEN_THICK, MONITOR_H, (monitor_x, DESK_D / 2.0 - 0.15, monitor_z), parts)
add_box("MonitorScreen", MONITOR_W - 0.03, 0.005, MONITOR_H - 0.03,
        (monitor_x, DESK_D / 2.0 - 0.15 - SCREEN_THICK / 2.0 - 0.003, monitor_z), screen_parts)

kb_z = DESK_H + 0.015
add_box("Keyboard", 0.44, 0.14, 0.02, (0.0, -0.05, kb_z), parts)

tower_x = DESK_W / 2.0 + 0.15
add_box("PCTower", 0.20, 0.45, 0.45, (tower_x, 0.0, 0.225), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
screen_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ComputerDesk_Informatica_A"
mesh_obj.data.name = "SM_ComputerDesk_Informatica_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_desk = bpy.data.materials.new(name="M_Wood_ComputerDesk")
mat_desk.use_nodes = True
bsdf_d = mat_desk.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.35, 0.24, 0.16, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.55

mat_device = bpy.data.materials.new(name="M_Plastic_ComputerDevice")
mat_device.use_nodes = True
bsdf_dv = mat_device.node_tree.nodes.get("Principled BSDF")
if bsdf_dv:
    bsdf_dv.inputs["Base Color"].default_value = (0.1, 0.1, 0.11, 1.0)
    bsdf_dv.inputs["Roughness"].default_value = 0.4

mat_screen = bpy.data.materials.new(name="M_Emit_ComputerScreen")
mat_screen.use_nodes = True
bsdf_s = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.05, 0.05, 0.08, 1.0)
    if "Emission Color" in bsdf_s.inputs:
        bsdf_s.inputs["Emission Color"].default_value = (0.3, 0.4, 0.55, 1.0)
        bsdf_s.inputs["Emission Strength"].default_value = 1.2

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_desk)
mesh_obj.data.materials.append(mat_device)
mesh_obj.data.materials.append(mat_screen)

mesh = mesh_obj.data
monitor_y = DESK_D / 2.0 - 0.15
screen_y = monitor_y - SCREEN_THICK / 2.0 - 0.003
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    is_screen = abs(cy - screen_y) < 0.01 and cz > DESK_H + 0.1
    is_device = (cz > DESK_H + 0.005) or (cx > DESK_W / 2.0 - 0.01)
    if is_screen:
        poly.material_index = 2
    elif is_device:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ComputerDesk_Informatica_A_00"
collision_obj.scale = (DESK_W, DESK_D, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Informatica\\SM_ComputerDesk_Informatica_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
