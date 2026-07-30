import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Puerta de la Boveda (Derecho). Marco fijo + hoja circular pesada como
# pieza separada (pivote en el canto, para poder animarse abriendo en
# Unreal) con rueda de manija. Capitulo 13: "Desapariciones
# clasificadas de otra manera" -- la boveda guarda esos archivos.
# Pivote del conjunto en el piso, centrado en el frente del marco.

FRAME_W = 1.6
FRAME_H = 2.2
FRAME_THICK = 0.25
DOOR_R = 0.7
DOOR_THICK = 0.15
WHEEL_R = 0.2

frame_parts = []
door_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0), vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


half_w = FRAME_W / 2.0
add_box("FrameLeft", 0.15, FRAME_THICK, FRAME_H, (-half_w + 0.075, 0.0, FRAME_H / 2.0), frame_parts)
add_box("FrameRight", 0.15, FRAME_THICK, FRAME_H, (half_w - 0.075, 0.0, FRAME_H / 2.0), frame_parts)
add_box("FrameTop", FRAME_W, FRAME_THICK, 0.15, (0.0, 0.0, FRAME_H - 0.075), frame_parts)

hinge_x = -half_w + 0.15 + DOOR_R
door_z = DOOR_R + 0.1
add_cyl("DoorLeaf", DOOR_R, DOOR_THICK, (hinge_x, 0.0, door_z), door_parts, rot=(1.5708, 0.0, 0.0))
add_cyl("Wheel", WHEEL_R, 0.05, (hinge_x, -DOOR_THICK / 2.0 - 0.03, door_z), door_parts, rot=(1.5708, 0.0, 0.0))
for a in range(4):
    rot_z = math.radians(45.0 + a * 90.0)
    add_box("Spoke_{:02d}".format(a), WHEEL_R * 1.8, 0.03, 0.03,
            (hinge_x, -DOOR_THICK / 2.0 - 0.03, door_z), door_parts, rot=(0.0, rot_z, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in frame_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = frame_parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object
frame_obj.name = "SM_VaultDoor_Derecho_A"
frame_obj.data.name = "SM_VaultDoor_Derecho_A_Mesh"

bpy.ops.object.select_all(action='DESELECT')
for p in door_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = door_parts[0]
bpy.ops.object.join()
door_obj = bpy.context.active_object
door_obj.name = "SM_DoorLeaf_VaultDerecho_A"
door_obj.data.name = "SM_DoorLeaf_VaultDerecho_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
for o in (frame_obj, door_obj):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

for o in (frame_obj, door_obj):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_VaultFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.25, 0.24, 0.22, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5
    bsdf_fr.inputs["Metallic"].default_value = 0.6
frame_obj.data.materials.clear()
frame_obj.data.materials.append(mat_frame)

mat_door = bpy.data.materials.new(name="M_Metal_VaultDoor")
mat_door.use_nodes = True
bsdf_d = mat_door.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.3, 0.29, 0.27, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.4
    bsdf_d.inputs["Metallic"].default_value = 0.75

mat_wheel = bpy.data.materials.new(name="M_Metal_VaultWheel")
mat_wheel.use_nodes = True
bsdf_wh = mat_wheel.node_tree.nodes.get("Principled BSDF")
if bsdf_wh:
    bsdf_wh.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_wh.inputs["Roughness"].default_value = 0.35
    bsdf_wh.inputs["Metallic"].default_value = 0.8

door_obj.data.materials.clear()
door_obj.data.materials.append(mat_door)
door_obj.data.materials.append(mat_wheel)

door_mesh = door_obj.data
wheel_min_y = -DOOR_THICK / 2.0 - 0.01
for poly in door_mesh.polygons:
    coords = [door_mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < wheel_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FRAME_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_VaultDoor_Derecho_A_00"
collision_obj.scale = (FRAME_W, FRAME_THICK + 0.3, FRAME_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Derecho\\SM_VaultDoor_Derecho_A.blend")

print("RESULT_NAME:", frame_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*frame_obj.dimensions))
print("DOOR_NAME:", door_obj.name)
print("DOOR_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*door_obj.dimensions))
