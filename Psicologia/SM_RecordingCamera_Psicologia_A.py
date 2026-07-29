import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Camara de video sobre tripode, laboratorio de Percepcion (Psicologia).
# Prop narrativo del Capitulo 9 ("reaccion del perro grabada"). Tripode
# de 3 patas + cabeza + cuerpo de camara con lente. Pivote en el piso,
# centrado entre las patas.

LEG_LEN = 0.9
HEAD_Z = 1.2
BODY_LEN = 0.25
BODY_W = 0.12
BODY_H = 0.12
LENS_R = 0.035
LENS_LEN = 0.10

parts = []
lens_parts = []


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


leg_radius_top = 0.03
leg_spread = 0.5
for i in range(3):
    angle = math.radians(90.0 + i * 120.0)
    leg_bottom = (leg_spread * math.cos(angle), leg_spread * math.sin(angle), 0.0)
    leg_top = (0.0, 0.0, HEAD_Z)
    mid = ((leg_bottom[0] + leg_top[0]) / 2.0, (leg_bottom[1] + leg_top[1]) / 2.0, (leg_bottom[2] + leg_top[2]) / 2.0)
    dx = leg_top[0] - leg_bottom[0]
    dy = leg_top[1] - leg_bottom[1]
    dz = leg_top[2] - leg_bottom[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    tilt = math.atan2(math.sqrt(dx * dx + dy * dy), dz)
    yaw = math.atan2(dy, dx)
    add_cyl("Leg_{:02d}".format(i), 0.02, length, mid, parts, rot=(0.0, tilt, yaw))

add_cyl("HeadHub", 0.06, 0.08, (0.0, 0.0, HEAD_Z), parts)

body_z = HEAD_Z + BODY_H / 2.0 + 0.04
add_box("CameraBody", BODY_LEN, BODY_W, BODY_H, (0.0, 0.0, body_z), parts)

lens_x = BODY_LEN / 2.0 + LENS_LEN / 2.0
add_cyl("Lens", LENS_R, LENS_LEN, (lens_x, 0.0, body_z), lens_parts, rot=(0.0, 1.5708, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
lens_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_RecordingCamera_Psicologia_A"
mesh_obj.data.name = "SM_RecordingCamera_Psicologia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_tripod = bpy.data.materials.new(name="M_Metal_CameraTripod")
mat_tripod.use_nodes = True
bsdf_t = mat_tripod.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.5
    bsdf_t.inputs["Metallic"].default_value = 0.6

mat_lens = bpy.data.materials.new(name="M_Glass_CameraLens")
mat_lens.use_nodes = True
bsdf_l = mat_lens.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.05, 0.08, 0.1, 1.0)
    bsdf_l.inputs["Roughness"].default_value = 0.1
    bsdf_l.inputs["Metallic"].default_value = 0.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_tripod)
mesh_obj.data.materials.append(mat_lens)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cx > BODY_LEN / 2.0 - 0.01 and abs(cz - body_z) < BODY_H:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, HEAD_Z / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_RecordingCamera_Psicologia_A_00"
collision_obj.scale = (leg_spread * 2.0, leg_spread * 2.0, HEAD_Z)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Psicologia\\SM_RecordingCamera_Psicologia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
