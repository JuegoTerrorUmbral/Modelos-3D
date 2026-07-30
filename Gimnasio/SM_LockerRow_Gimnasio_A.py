import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Fila de casilleros, Vestidores (Gimnasio). Capitulo 14: "Voces de
# Vestidores". Modulo repetible de 6 casilleros con puertas marcadas
# por color alterno y rejillas de ventilacion. Pivote en el piso,
# centrado en el frente.

N_LOCKERS = 6
LOCKER_W = 0.35
LOCKER_D = 0.5
LOCKER_H = 1.8

ROW_W = N_LOCKERS * LOCKER_W

parts = []
door_parts = []
vent_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Body", ROW_W, LOCKER_D, LOCKER_H, (0.0, 0.0, LOCKER_H / 2.0), parts)

door_y = -LOCKER_D / 2.0 - 0.01
for i in range(N_LOCKERS):
    dx = -ROW_W / 2.0 + LOCKER_W / 2.0 + LOCKER_W * i
    target = door_parts
    add_box("Door_{:02d}".format(i), LOCKER_W - 0.02, 0.02, LOCKER_H - 0.05, (dx, door_y, LOCKER_H / 2.0), target)
    vent_z = LOCKER_H - 0.25
    add_box("Vent_{:02d}".format(i), LOCKER_W - 0.1, 0.01, 0.1, (dx, door_y - 0.015, vent_z), vent_parts)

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
for p in vent_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = vent_parts[0]
bpy.ops.object.join()
vent_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
door_obj.select_set(True)
vent_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_LockerRow_Gimnasio_A"
mesh_obj.data.name = "SM_LockerRow_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_LockerBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.5
    bsdf_b.inputs["Metallic"].default_value = 0.4

mat_door_a = bpy.data.materials.new(name="M_Paint_LockerDoorA")
mat_door_a.use_nodes = True
bsdf_da = mat_door_a.node_tree.nodes.get("Principled BSDF")
if bsdf_da:
    bsdf_da.inputs["Base Color"].default_value = (0.15, 0.35, 0.45, 1.0)
    bsdf_da.inputs["Roughness"].default_value = 0.55

mat_door_b = bpy.data.materials.new(name="M_Paint_LockerDoorB")
mat_door_b.use_nodes = True
bsdf_db = mat_door_b.node_tree.nodes.get("Principled BSDF")
if bsdf_db:
    bsdf_db.inputs["Base Color"].default_value = (0.45, 0.2, 0.15, 1.0)
    bsdf_db.inputs["Roughness"].default_value = 0.55

mat_vent = bpy.data.materials.new(name="M_Metal_LockerVent")
mat_vent.use_nodes = True
bsdf_v = mat_vent.node_tree.nodes.get("Principled BSDF")
if bsdf_v:
    bsdf_v.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1.0)
    bsdf_v.inputs["Roughness"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_door_a)
mesh_obj.data.materials.append(mat_door_b)
mesh_obj.data.materials.append(mat_vent)

mesh = mesh_obj.data
vent_min_y = door_y - 0.012
door_max_y = door_y + 0.008
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if cy < vent_min_y:
        poly.material_index = 3
    elif cy < door_max_y:
        col = int((cx + ROW_W / 2.0) / LOCKER_W)
        poly.material_index = 1 if col % 2 == 0 else 2

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, LOCKER_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_LockerRow_Gimnasio_A_00"
collision_obj.scale = (ROW_W, LOCKER_D, LOCKER_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_LockerRow_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
