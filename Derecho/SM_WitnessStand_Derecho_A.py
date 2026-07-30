import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Estrado de testigos, Sala de Juicio (Derecho). Plataforma pequeña +
# barandal frontal en U. Pivote en el piso, centrado.

PLATFORM_W = 0.9
PLATFORM_D = 0.9
PLATFORM_H = 0.15
RAIL_H = 1.0
RAIL_THICK = 0.06

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Platform", PLATFORM_W, PLATFORM_D, PLATFORM_H, (0.0, 0.0, PLATFORM_H / 2.0), parts)

rail_z = PLATFORM_H + RAIL_H / 2.0
half_w = PLATFORM_W / 2.0
half_d = PLATFORM_D / 2.0
add_box("Rail_Front", PLATFORM_W, RAIL_THICK, RAIL_H, (0.0, -half_d + RAIL_THICK / 2.0, rail_z), parts)
add_box("Rail_Left", RAIL_THICK, PLATFORM_D, RAIL_H, (-half_w + RAIL_THICK / 2.0, 0.0, rail_z), parts)
add_box("Rail_Right", RAIL_THICK, PLATFORM_D, RAIL_H, (half_w - RAIL_THICK / 2.0, 0.0, rail_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_WitnessStand_Derecho_A"
mesh_obj.data.name = "SM_WitnessStand_Derecho_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_WitnessStand")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.3, 0.19, 0.11, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)

total_h = PLATFORM_H + RAIL_H
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, total_h / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_WitnessStand_Derecho_A_00"
collision_obj.scale = (PLATFORM_W, PLATFORM_D, total_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Derecho\\SM_WitnessStand_Derecho_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
