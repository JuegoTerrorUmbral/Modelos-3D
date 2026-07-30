import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Haz de cables del Nucleo de la Rectoria (Capitulo 17: "Cables").
# Modulo repetible de 2 m de largo, pivote en el extremo inicial
# (x=0) para poder encadenar tramos en Unreal a lo largo del piso o
# de una pared. 7 cables en empaquetado hexagonal + 3 abrazaderas.

LENGTH = 2.0
CABLE_R = 0.02
BUNDLE_CY = 0.075  # altura del centro del haz sobre el piso

cable_parts = []
tie_parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


# Empaquetado hexagonal: 1 cable central + 6 alrededor.
offsets = [(0.0, 0.0)]
for k in range(6):
    ang = math.radians(k * 60.0)
    offsets.append((0.045 * math.cos(ang), 0.045 * math.sin(ang)))

rot_lengthwise = (0.0, math.radians(90.0), 0.0)
for i, (dy, dz) in enumerate(offsets):
    add_cyl("Cable_{:02d}".format(i), CABLE_R, LENGTH,
            (LENGTH / 2.0, dy, BUNDLE_CY + dz), cable_parts, rot=rot_lengthwise)

# Abrazaderas (zip-ties) a lo largo del haz.
for i, tx in enumerate([0.2, 1.0, 1.8]):
    add_box("Tie_{:02d}".format(i), 0.03, 0.15, 0.15, (tx, 0.0, BUNDLE_CY), tie_parts)


def join_group(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.active_object


cable_obj = join_group(cable_parts)
tie_obj = join_group(tie_parts)

mat_cable = bpy.data.materials.new(name="M_Rubber_CableBundle")
mat_cable.use_nodes = True
bsdf_cable = mat_cable.node_tree.nodes.get("Principled BSDF")
if bsdf_cable:
    bsdf_cable.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1.0)
    bsdf_cable.inputs["Roughness"].default_value = 0.85
    bsdf_cable.inputs["Metallic"].default_value = 0.0
cable_obj.data.materials.clear()
cable_obj.data.materials.append(mat_cable)

mat_tie = bpy.data.materials.new(name="M_Plastic_CableTie")
mat_tie.use_nodes = True
bsdf_tie = mat_tie.node_tree.nodes.get("Principled BSDF")
if bsdf_tie:
    bsdf_tie.inputs["Base Color"].default_value = (0.16, 0.16, 0.17, 1.0)
    bsdf_tie.inputs["Roughness"].default_value = 0.5
    bsdf_tie.inputs["Metallic"].default_value = 0.1
tie_obj.data.materials.clear()
tie_obj.data.materials.append(mat_tie)

bpy.ops.object.select_all(action='DESELECT')
cable_obj.select_set(True)
tie_obj.select_set(True)
bpy.context.view_layer.objects.active = cable_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_CableBundle_Rectoria_A"
mesh_obj.data.name = "SM_CableBundle_Rectoria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(LENGTH / 2.0, 0.0, BUNDLE_CY))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_CableBundle_Rectoria_A_00"
collision_obj.scale = (LENGTH, 0.15, 0.15)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_CableBundle_Rectoria_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_CableBundle_Rectoria_A.fbx"

bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
