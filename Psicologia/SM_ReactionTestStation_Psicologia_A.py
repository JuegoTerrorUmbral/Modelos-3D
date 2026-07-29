import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Consola de pruebas de percepcion y reflejos, laboratorio de
# Percepcion (Psicologia). Capitulo 9: "Observacion de reflejos".
# Escritorio con panel de botones/luces y una pantalla pequeña. Pivote
# en el piso, centrado.

DESK_W = 1.4
DESK_D = 0.7
DESK_H = 0.75
TOP_THICK = 0.04
LEG_SIZE = 0.05
N_BUTTONS = 4

parts = []
light_parts = []
screen_parts = []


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


top_z = DESK_H - TOP_THICK / 2.0
add_box("Top", DESK_W, DESK_D, TOP_THICK, (0.0, 0.0, top_z), parts)

leg_h = DESK_H - TOP_THICK
half_w = DESK_W / 2.0 - LEG_SIZE / 2.0 - 0.05
half_d = DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_w, half_w):
    for ly in (-half_d, half_d):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h, (lx, ly, leg_h / 2.0), parts)

panel_x = -0.3
panel_z = DESK_H + 0.02
add_box("ButtonPanel", 0.5, 0.25, 0.03, (panel_x, 0.0, panel_z), parts)

button_spacing = 0.35 / (N_BUTTONS - 1)
for i in range(N_BUTTONS):
    bx = panel_x - 0.175 + button_spacing * i
    add_cyl("Button_{:02d}".format(i), 0.025, 0.02, (bx, 0.0, panel_z + 0.025), light_parts)

screen_x = 0.35
screen_z = DESK_H + 0.15
add_box("ScreenBody", 0.28, 0.03, 0.20, (screen_x, 0.0, screen_z), parts)
add_box("ScreenDisplay", 0.24, 0.01, 0.16, (screen_x, -0.02, screen_z), screen_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in light_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = light_parts[0]
bpy.ops.object.join()
light_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
light_obj.select_set(True)
screen_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ReactionTestStation_Psicologia_A"
mesh_obj.data.name = "SM_ReactionTestStation_Psicologia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_desk = bpy.data.materials.new(name="M_Metal_ReactionStationDesk")
mat_desk.use_nodes = True
bsdf_d = mat_desk.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.65, 0.66, 0.68, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.4
    bsdf_d.inputs["Metallic"].default_value = 0.5

mat_button = bpy.data.materials.new(name="M_Emit_ReactionStationButton")
mat_button.use_nodes = True
bsdf_b = mat_button.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.15, 0.15, 1.0)
    if "Emission Color" in bsdf_b.inputs:
        bsdf_b.inputs["Emission Color"].default_value = (0.9, 0.15, 0.1, 1.0)
        bsdf_b.inputs["Emission Strength"].default_value = 1.5

mat_screen = bpy.data.materials.new(name="M_Emit_ReactionStationScreen")
mat_screen.use_nodes = True
bsdf_s = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.05, 0.1, 0.15, 1.0)
    if "Emission Color" in bsdf_s.inputs:
        bsdf_s.inputs["Emission Color"].default_value = (0.2, 0.5, 0.85, 1.0)
        bsdf_s.inputs["Emission Strength"].default_value = 1.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_desk)
mesh_obj.data.materials.append(mat_button)
mesh_obj.data.materials.append(mat_screen)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cz > panel_z + 0.01 and abs(cx - panel_x) < 0.3:
        poly.material_index = 1
    elif cx > screen_x - 0.13 and cy < -0.01 and cz > DESK_H + 0.04:
        poly.material_index = 2

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ReactionTestStation_Psicologia_A_00"
collision_obj.scale = (DESK_W, DESK_D, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Psicologia\\SM_ReactionTestStation_Psicologia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
