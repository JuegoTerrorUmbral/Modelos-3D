import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Segmento modular de Acera (guion seccion 11, CALLES: "Aceras: 2,5 a 3 m").
# Ancho medio del rango (2.75 m) x 20 m de largo, pieza repetible.
# Losas de concreto con juntas cada ~1.5 m marcadas como segundo material
# sutil (mismas losas, apenas mas oscuras, simulando la junta de dilatacion).
# Convencion de ejes: X = ancho de la acera, Y = largo.

WIDTH = 2.75
LENGTH = 20.0
FLOOR_THICK = 0.12
JOINT_WIDTH = 0.05
JOINT_THICK = 0.015
JOINT_SPACING = 1.5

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


add_box("Floor", WIDTH, LENGTH, FLOOR_THICK, (0.0, 0.0, FLOOR_THICK / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_AceraSegment_Exteriores_A"
mesh_obj.data.name = "SM_AceraSegment_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_concrete = bpy.data.materials.new(name="M_PLACEHOLDER_Concreto")
mat_concrete.use_nodes = True
bsdf_c = mat_concrete.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.55, 0.55, 0.52, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.75
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_concrete)

mat_joint = bpy.data.materials.new(name="M_Concrete_AceraJoint")
mat_joint.use_nodes = True
bsdf_j = mat_joint.node_tree.nodes.get("Principled BSDF")
if bsdf_j:
    bsdf_j.inputs["Base Color"].default_value = (0.32, 0.32, 0.3, 1.0)
    bsdf_j.inputs["Roughness"].default_value = 0.85

# Juntas de losa: objetos propios con su propio material, unidos DESPUES
# de asignar el material base al piso completo (mismo criterio seguro que
# la linea de la Avenida: material por objeto antes del join final, sin
# depender de umbrales de posicion sobre el piso grande).
joint_parts = []
joint_z = FLOOR_THICK + JOINT_THICK / 2.0
y = -LENGTH / 2.0 + JOINT_SPACING
idx = 0
while y < LENGTH / 2.0 - 0.01:
    joint = add_box("Joint_{}".format(idx), WIDTH, JOINT_WIDTH, JOINT_THICK, (0.0, y, joint_z), joint_parts)
    joint.data.materials.append(mat_joint)
    y += JOINT_SPACING
    idx += 1

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
for j in joint_parts:
    j.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.join()

final_obj = bpy.context.active_object
final_obj.name = "SM_AceraSegment_Exteriores_A"
final_obj.data.name = "SM_AceraSegment_Exteriores_A_Mesh"

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_AceraSegment_Exteriores_A_00"
collision_obj.scale = (WIDTH, LENGTH, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_AceraSegment_Exteriores_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_AceraSegment_Exteriores_A.fbx"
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

print("RESULT_NAME:", final_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*final_obj.dimensions))
