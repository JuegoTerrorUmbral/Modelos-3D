import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Escalera de piscina, para SM_Piscina_Gimnasio_A. Dos rieles curvos
# (aproximados con cilindros angulados) + 3 peldaños. Pivote en el
# borde de la piscina (Z=0), la escalera baja hacia el agua (Z
# negativo) y se curva hacia arriba sobre el borde.

RAIL_SPACING = 0.5
RAIL_R = 0.02
STEP_DEPTH = -1.2
N_STEPS = 3
ABOVE_DECK = 0.7

parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


rail_len = ABOVE_DECK - STEP_DEPTH
rail_center_z = (ABOVE_DECK + STEP_DEPTH) / 2.0
for rx in (-RAIL_SPACING / 2.0, RAIL_SPACING / 2.0):
    add_cyl("Rail_{}".format(rx), RAIL_R, rail_len, (rx, 0.0, rail_center_z), parts)

step_spacing = abs(STEP_DEPTH) / (N_STEPS + 1)
for i in range(N_STEPS):
    sz = -step_spacing * (i + 1)
    add_box("Step_{:02d}".format(i), RAIL_SPACING - 0.05, 0.15, 0.03, (0.0, 0.05, sz), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_PoolLadder_Gimnasio_A"
mesh_obj.data.name = "SM_PoolLadder_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_metal = bpy.data.materials.new(name="M_Metal_PoolLadder")
mat_metal.use_nodes = True
bsdf_m = mat_metal.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.8, 0.8, 0.78, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.3
    bsdf_m.inputs["Metallic"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_metal)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, rail_center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_PoolLadder_Gimnasio_A_00"
collision_obj.scale = (RAIL_SPACING + 0.1, 0.2, rail_len)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_PoolLadder_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
