import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Cabina de ascensor de Medicina. Prop narrativo clave del Capitulo 8:
# "Ascensor ofrece pisos llamados Recuerdos, Transferencia y
# Desconexion". Cabina (piso + 3 paredes + techo, frente abierto para
# la puerta) + puerta corrediza como pieza separada (SM_DoorLeaf) +
# panel de 3 botones en la pared interior derecha. Los nombres de los
# pisos son contenido de arte final (etiquetas de texto); aqui los 3
# botones se marcan solo por posicion/color, listos para recibir el
# texto en la pasada de arte.
#
# Pivote en el piso, centrado en el frente de la cabina (linea de la
# puerta).

CAB_W = 1.6
CAB_D = 1.6
CAB_H = 2.3
WALL_THICK = 0.06

parts = []
door_parts = []
button_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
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


half_w = CAB_W / 2.0
half_d = CAB_D / 2.0

add_box("Floor", CAB_W, CAB_D, 0.05, (0.0, half_d - CAB_D / 2.0 + 0.0, -0.025), parts)
add_box("Ceiling", CAB_W, CAB_D, 0.05, (0.0, 0.0, CAB_H + 0.025), parts)
add_box("Wall_Back", CAB_W, WALL_THICK, CAB_H, (0.0, half_d - WALL_THICK / 2.0, CAB_H / 2.0), parts)
add_box("Wall_Left", WALL_THICK, CAB_D, CAB_H, (-half_w + WALL_THICK / 2.0, 0.0, CAB_H / 2.0), parts)
add_box("Wall_Right", WALL_THICK, CAB_D, CAB_H, (half_w - WALL_THICK / 2.0, 0.0, CAB_H / 2.0), parts)

door_z = CAB_H / 2.0
add_box("DoorLeaf", CAB_W - 0.10, 0.05, CAB_H - 0.05,
        (0.0, -half_d + 0.025, door_z), door_parts)

panel_x = half_w - WALL_THICK - 0.03
panel_z = 1.2
add_box("ButtonPanel", 0.06, 0.25, 0.35, (panel_x, 0.0, panel_z), parts)

button_y_positions = [-0.09, 0.0, 0.09]
for i, by in enumerate(button_y_positions):
    add_cyl("Button_{:02d}".format(i), 0.02, 0.015,
            (panel_x - 0.03 - 0.0075, by, panel_z), button_parts,
            rot=(0.0, 1.5708, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
cab_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in button_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = button_parts[0]
bpy.ops.object.join()
button_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
cab_obj.select_set(True)
button_obj.select_set(True)
bpy.context.view_layer.objects.active = cab_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Elevator_Medicina_A"
mesh_obj.data.name = "SM_Elevator_Medicina_A_Mesh"

door_obj = door_parts[0]
door_obj.name = "SM_DoorLeaf_ElevatorMedicina_A"
door_obj.data.name = "SM_DoorLeaf_ElevatorMedicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
for o in (mesh_obj, door_obj):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

for o in (mesh_obj, door_obj):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')

mat_wall = bpy.data.materials.new(name="M_Metal_ElevatorWall")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.6, 0.6, 0.62, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.4
    bsdf_w.inputs["Metallic"].default_value = 0.6

mat_panel = bpy.data.materials.new(name="M_Metal_ElevatorPanel")
mat_panel.use_nodes = True
bsdf_p = mat_panel.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.3
    bsdf_p.inputs["Metallic"].default_value = 0.7

mat_button = bpy.data.materials.new(name="M_PLACEHOLDER_ElevatorButtonLabel")
mat_button.use_nodes = True
bsdf_b = mat_button.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.75, 0.2, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wall)
mesh_obj.data.materials.append(mat_panel)
mesh_obj.data.materials.append(mat_button)

mesh = mesh_obj.data
panel_min_x = panel_x - 0.06
panel_max_x = half_w - WALL_THICK - 0.005
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if panel_min_x < cx < panel_max_x:
        is_button = False
        if cx < panel_x - 0.045:
            for by in button_y_positions:
                if abs(cy - by) < 0.025:
                    is_button = True
                    break
        poly.material_index = 2 if is_button else 1

mat_door = bpy.data.materials.new(name="M_Metal_ElevatorDoor")
mat_door.use_nodes = True
bsdf_d = mat_door.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.35
    bsdf_d.inputs["Metallic"].default_value = 0.7
door_obj.data.materials.clear()
door_obj.data.materials.append(mat_door)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, WALL_THICK, CAB_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Elevator_Medicina_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_Elevator_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
print("DOOR_NAME:", door_obj.name)
print("DOOR_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*door_obj.dimensions))
