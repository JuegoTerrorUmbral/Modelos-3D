import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Maniqui/estatua humana de pie, Artes. Prop narrativo repetible del
# Capitulo 11: "Actores inmoviles", "Esculturas Humanas", "Maniquies
# representan el accidente" (grupo de estos en el escenario). Figura
# humanoide simplificada, de pie, brazos pegados al cuerpo. Pivote en
# el piso, centrado entre los pies.

LEG_LEN = 0.85
LEG_R = 0.06
PELVIS_H = 0.20
PELVIS_W = 0.30
PELVIS_D = 0.20
TORSO_H = 0.55
TORSO_W = 0.35
TORSO_D = 0.20
HEAD_R = 0.11
ARM_LEN = 0.60
ARM_R = 0.045

parts = []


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


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


leg_z = LEG_LEN / 2.0
for lx in (-0.09, 0.09):
    add_cyl("Leg_{}".format(lx), LEG_R, LEG_LEN, (lx, 0.0, leg_z), parts)

pelvis_z = LEG_LEN + PELVIS_H / 2.0
add_box("Pelvis", PELVIS_W, PELVIS_D, PELVIS_H, (0.0, 0.0, pelvis_z), parts)

torso_z = LEG_LEN + PELVIS_H + TORSO_H / 2.0
add_box("Torso", TORSO_W, TORSO_D, TORSO_H, (0.0, 0.0, torso_z), parts)

arm_z_top = LEG_LEN + PELVIS_H + TORSO_H
arm_z = arm_z_top - ARM_LEN / 2.0
for ax in (-TORSO_W / 2.0 - ARM_R - 0.01, TORSO_W / 2.0 + ARM_R + 0.01):
    add_cyl("Arm_{}".format(ax), ARM_R, ARM_LEN, (ax, 0.0, arm_z), parts)

head_z = LEG_LEN + PELVIS_H + TORSO_H + HEAD_R
add_sphere("Head", HEAD_R, (0.0, 0.0, head_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MannequinActor_Artes_A"
mesh_obj.data.name = "SM_MannequinActor_Artes_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plaster_MannequinActorBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.82, 0.80, 0.75, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.75

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)

total_h = head_z + HEAD_R
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, total_h / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MannequinActor_Artes_A_00"
collision_obj.scale = (TORSO_W + ARM_R * 2.0 + 0.1, TORSO_D + 0.1, total_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Artes\\SM_MannequinActor_Artes_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
