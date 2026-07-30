import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Rig de luces de escenario, Escenario (Artes). Capitulo 11: "Actores
# cambian con la luz", "Directora nunca entra en iluminacion". Truss
# horizontal colgado del techo con 4 focos apuntando hacia abajo.
# Pivote en el punto de montaje del techo (Z=0), el truss cuelga hacia
# abajo.

TRUSS_LEN = 4.0
TRUSS_SIZE = 0.15
HANGER_LEN = 0.3
N_LIGHTS = 4
LIGHT_R = 0.09
LIGHT_LEN = 0.20

parts = []
lens_parts = []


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


truss_z = -HANGER_LEN - TRUSS_SIZE / 2.0
add_box("Truss", TRUSS_LEN, TRUSS_SIZE, TRUSS_SIZE, (0.0, 0.0, truss_z), parts)

for hx in (-TRUSS_LEN / 2.0 + 0.2, TRUSS_LEN / 2.0 - 0.2):
    add_cyl("Hanger_{}".format(hx), 0.02, HANGER_LEN, (hx, 0.0, -HANGER_LEN / 2.0), parts)

light_spacing = (TRUSS_LEN - 0.6) / (N_LIGHTS - 1)
light_top_z = truss_z - TRUSS_SIZE / 2.0
light_z = light_top_z - LIGHT_LEN / 2.0
for i in range(N_LIGHTS):
    lx = -TRUSS_LEN / 2.0 + 0.3 + light_spacing * i
    add_cyl("LightBody_{:02d}".format(i), LIGHT_R, LIGHT_LEN, (lx, 0.0, light_z), parts)
    lens_z = light_z - LIGHT_LEN / 2.0 - 0.005
    add_cyl("LightLens_{:02d}".format(i), LIGHT_R - 0.015, 0.01, (lx, 0.0, lens_z), lens_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in lens_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = lens_parts[0]
bpy.ops.object.join()
lens_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
lens_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_StageLightRig_Artes_A"
mesh_obj.data.name = "SM_StageLightRig_Artes_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_metal = bpy.data.materials.new(name="M_Metal_StageLightRig")
mat_metal.use_nodes = True
bsdf_m = mat_metal.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.1, 0.1, 0.11, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.45
    bsdf_m.inputs["Metallic"].default_value = 0.6

mat_lens = bpy.data.materials.new(name="M_Emit_StageLightLens")
mat_lens.use_nodes = True
bsdf_l = mat_lens.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (1.0, 0.95, 0.8, 1.0)
    if "Emission Color" in bsdf_l.inputs:
        bsdf_l.inputs["Emission Color"].default_value = (1.0, 0.92, 0.7, 1.0)
        bsdf_l.inputs["Emission Strength"].default_value = 4.0

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_metal)
mesh_obj.data.materials.append(mat_lens)

mesh = mesh_obj.data
lens_max_z = light_z - LIGHT_LEN / 2.0 - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz < lens_max_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, truss_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_StageLightRig_Artes_A_00"
collision_obj.scale = (TRUSS_LEN, TRUSS_SIZE, TRUSS_SIZE + LIGHT_LEN)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Artes\\SM_StageLightRig_Artes_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
