import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Microscopio de laboratorio (Ciencias, Biologia). Prop narrativo clave
# del Capitulo 6: "Microscopio muestra una persona detras del grupo".
# Base + poste + brazo angulado + ocular + platina. Pivote en la base,
# se coloca sobre SM_LabTable_Ciencias_A u otras mesas.

BASE_W = 0.20
BASE_D = 0.26
BASE_H = 0.03
POST_H = 0.16
POST_SIZE = 0.03
STAGE_Z = BASE_H + POST_H * 0.4
ARM_LEN = 0.20
EYEPIECE_R = 0.015
EYEPIECE_H = 0.08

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


add_box("Base", BASE_W, BASE_D, BASE_H, (0.0, 0.0, BASE_H / 2.0), parts)

post_x = -BASE_W / 2.0 + POST_SIZE / 2.0 + 0.02
post_z = BASE_H + POST_H / 2.0
add_box("Post", POST_SIZE, POST_SIZE, POST_H, (post_x, 0.0, post_z), parts)

stage_z = BASE_H + POST_H * 0.35
add_box("Stage", 0.12, 0.10, 0.015, (post_x + 0.05, 0.0, stage_z), parts)

arm_angle = math.radians(35.0)
arm_top_z = BASE_H + POST_H
arm_center_x = post_x + (ARM_LEN / 2.0) * math.cos(arm_angle)
arm_center_z = arm_top_z + (ARM_LEN / 2.0) * math.sin(arm_angle)
add_box("Arm", ARM_LEN, 0.035, 0.035, (arm_center_x, 0.0, arm_center_z), parts,
        rot=(0.0, -arm_angle, 0.0))

head_x = post_x + ARM_LEN * math.cos(arm_angle)
head_z = arm_top_z + ARM_LEN * math.sin(arm_angle)
add_box("Head", 0.05, 0.06, 0.05, (head_x, 0.0, head_z), parts)

eyepiece_z = head_z + 0.03 + EYEPIECE_H / 2.0
add_cyl("Eyepiece", EYEPIECE_R, EYEPIECE_H, (head_x, 0.0, eyepiece_z), parts)

objective_z = head_z - 0.03 - 0.04
add_cyl("Objective", 0.018, 0.08, (head_x, 0.0, head_z - 0.03 - 0.04), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Microscope_Ciencias_A"
mesh_obj.data.name = "SM_Microscope_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_MicroscopeBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.35
    bsdf_b.inputs["Metallic"].default_value = 0.6

mat_chrome = bpy.data.materials.new(name="M_Chrome_MicroscopeLens")
mat_chrome.use_nodes = True
bsdf_c = mat_chrome.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.7, 0.72, 0.75, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.15
    bsdf_c.inputs["Metallic"].default_value = 0.95

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_chrome)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > head_z - 0.01:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (BASE_H + POST_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Microscope_Ciencias_A_00"
collision_obj.scale = (BASE_W, BASE_D, BASE_H + POST_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_Microscope_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
