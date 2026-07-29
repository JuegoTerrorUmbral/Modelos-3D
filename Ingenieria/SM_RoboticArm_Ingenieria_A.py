import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Brazo robotico fijo del laboratorio de robotica de Ingenieria
# (FUR-ING-006). Escenario de la "Secuencia de brazos roboticos"
# (acertijo del Capitulo 5). Diseno en L, solo cajas y cilindros
# alineados a los ejes (sin rotaciones de brazo anguladas): base ->
# poste vertical -> brazo horizontal -> pinza. Mas simple y sin
# riesgo de bugs de geometria que un brazo con articulaciones en
# angulo. Pivote en la base, en el piso.

BASE_RADIUS = 0.25
BASE_H = 0.15
POST_THICK = 0.12
POST_H = 0.55
ARM_LEN = 0.45
ARM_THICK = 0.10

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


def add_cyl(name, radius, depth, loc):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    parts.append(obj)
    return obj


add_cyl("Base", BASE_RADIUS, BASE_H, (0.0, 0.0, BASE_H / 2.0))

post_z0 = BASE_H
add_box("Post", POST_THICK, POST_THICK, POST_H, (0.0, 0.0, post_z0 + POST_H / 2.0))

joint_z = post_z0 + POST_H
add_cyl("Joint", ARM_THICK / 2.0 + 0.015, ARM_THICK, (0.0, 0.0, joint_z))

add_box("Arm", ARM_LEN, ARM_THICK, ARM_THICK, (ARM_LEN / 2.0, 0.0, joint_z))

grip_x = ARM_LEN
for sy in (-1, 1):
    add_box("GripperFinger_{}".format(sy), 0.10, 0.02, 0.12,
            (grip_x + 0.05, sy * 0.03, joint_z - 0.09))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_RoboticArm_Ingenieria_A"
mesh_obj.data.name = "SM_RoboticArm_Ingenieria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new(name="M_Metal_RoboticArm")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.85, 0.55, 0.05, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.6

mat_joint = bpy.data.materials.new(name="M_Metal_RoboticArmJoint")
mat_joint.use_nodes = True
bsdf_jt = mat_joint.node_tree.nodes.get("Principled BSDF")
if bsdf_jt:
    bsdf_jt.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_jt.inputs["Roughness"].default_value = 0.35
    if "Metallic" in bsdf_jt.inputs:
        bsdf_jt.inputs["Metallic"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat)
mesh_obj.data.materials.append(mat_joint)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    near_base_or_joint = (cz < BASE_H + 0.001) or \
        (abs(cz - joint_z) < ARM_THICK / 2.0 + 0.02 and cx * cx + cy * cy < (ARM_THICK / 2.0 + 0.02) ** 2)
    if near_base_or_joint:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, BASE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_RoboticArm_Ingenieria_A_00"
collision_obj.scale = (BASE_RADIUS * 2.0, BASE_RADIUS * 2.0, BASE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_RoboticArm_Ingenieria_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
