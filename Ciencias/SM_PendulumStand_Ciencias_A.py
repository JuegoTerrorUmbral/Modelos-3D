import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Soporte de pendulo de demostracion (Ciencias, Fisica). Prop narrativo
# clave del Capitulo 6: "Pendulos apuntan a imitadores". Marco en A
# (dos patas + travesano superior) con un pendulo colgando (varilla +
# bola) ligeramente desviado del centro, sugiriendo que esta en
# movimiento. Pivote en el piso, centrado en la base.

FRAME_W = 1.0
FRAME_H = 2.0
FOOT_SPAN = 0.6
POST_SIZE = 0.05
BOB_RADIUS = 0.08
ROD_LEN = 1.5
SWING_OFFSET = 0.35

parts = []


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


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


add_box("CrossBeam", FRAME_W, POST_SIZE, POST_SIZE, (0.0, 0.0, FRAME_H - POST_SIZE / 2.0), parts)

for side in (-1.0, 1.0):
    post_x = side * (FRAME_W / 2.0 - POST_SIZE / 2.0)
    add_box("Post_{}".format(side), POST_SIZE, POST_SIZE, FRAME_H, (post_x, 0.0, FRAME_H / 2.0), parts)
    add_box("Foot_{}".format(side), POST_SIZE, FOOT_SPAN, POST_SIZE,
            (post_x, 0.0, POST_SIZE / 2.0), parts)

pivot_z = FRAME_H - POST_SIZE
rod_bottom_z = pivot_z - ROD_LEN
rod_center_x = SWING_OFFSET / 2.0
rod_center_z = (pivot_z + rod_bottom_z) / 2.0
rod_angle = math.atan2(SWING_OFFSET, ROD_LEN)
add_cyl("Rod", 0.008, ROD_LEN / math.cos(rod_angle), (rod_center_x, 0.0, rod_center_z), parts,
        rot=(0.0, rod_angle, 0.0))

bob_x = SWING_OFFSET
bob_z = rod_bottom_z
add_sphere("Bob", BOB_RADIUS, (bob_x, 0.0, bob_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_PendulumStand_Ciencias_A"
mesh_obj.data.name = "SM_PendulumStand_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_PendulumFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5
    bsdf_fr.inputs["Metallic"].default_value = 0.7

mat_bob = bpy.data.materials.new(name="M_Brass_PendulumBob")
mat_bob.use_nodes = True
bsdf_bb = mat_bob.node_tree.nodes.get("Principled BSDF")
if bsdf_bb:
    bsdf_bb.inputs["Base Color"].default_value = (0.65, 0.5, 0.15, 1.0)
    bsdf_bb.inputs["Roughness"].default_value = 0.3
    bsdf_bb.inputs["Metallic"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_bob)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx - bob_x) < BOB_RADIUS + 0.02 and abs(cz - bob_z) < BOB_RADIUS + 0.02:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FRAME_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_PendulumStand_Ciencias_A_00"
collision_obj.scale = (FRAME_W, FOOT_SPAN, FRAME_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_PendulumStand_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
