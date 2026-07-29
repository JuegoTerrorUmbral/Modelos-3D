import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Maniqui de entrenamiento medico, sala de Simulacion. Prop narrativo
# clave del Capitulo 8: "Maniqui reproduce mensajes de Nicolas".
# Figura humanoide simplificada, tumbada boca arriba (para colocarse
# sobre SM_SimulationBed_Medicina_A u otra superficie plana). Pivote
# en el punto de contacto con la superficie (Z=0), centrado en la
# cadera en X e Y.

HEAD_R = 0.11
TORSO_LEN = 0.55
TORSO_W = 0.35
TORSO_H = 0.22
PELVIS_LEN = 0.30
PELVIS_W = 0.33
PELVIS_H = 0.20
LEG_LEN = 0.75
LEG_R = 0.08
ARM_LEN = 0.50
ARM_R = 0.05

parts = []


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


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


pelvis_z = PELVIS_H / 2.0
add_box("Pelvis", PELVIS_LEN, PELVIS_W, PELVIS_H, (0.0, 0.0, pelvis_z), parts)

torso_x = -PELVIS_LEN / 2.0 - TORSO_LEN / 2.0
torso_z = TORSO_H / 2.0
add_box("Torso", TORSO_LEN, TORSO_W, TORSO_H, (torso_x, 0.0, torso_z), parts)

head_x = torso_x - TORSO_LEN / 2.0 - HEAD_R
head_z = HEAD_R
add_sphere("Head", HEAD_R, (head_x, 0.0, head_z), parts)

leg_x = PELVIS_LEN / 2.0 + LEG_LEN / 2.0
leg_z = LEG_R
for ly in (-0.09, 0.09):
    add_cyl("Leg_{}".format(ly), LEG_R, LEG_LEN, (leg_x, ly, leg_z), parts,
            rot=(0.0, 1.5708, 0.0))

arm_x = torso_x
arm_z = ARM_R
for ly in (-TORSO_W / 2.0 - ARM_R - 0.02, TORSO_W / 2.0 + ARM_R + 0.02):
    add_cyl("Arm_{}".format(ly), ARM_R, ARM_LEN, (arm_x, ly, arm_z), parts,
            rot=(0.0, 1.5708, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Mannequin_Medicina_A"
mesh_obj.data.name = "SM_Mannequin_Medicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_MannequinBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.72, 0.6, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.55

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=((torso_x + leg_x) / 2.0, 0.0, TORSO_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Mannequin_Medicina_A_00"
collision_obj.scale = (abs(head_x - (leg_x + LEG_LEN / 2.0)), TORSO_W + 0.3, TORSO_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_Mannequin_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
