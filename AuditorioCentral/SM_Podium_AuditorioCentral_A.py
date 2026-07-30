import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Podio/atril del Escenario, Auditorio Central. Capitulo 12: "Profesor
# hace preguntas". Cuerpo en cuña con superficie inclinada para notas.
# Pivote en el piso, centrado en el frente.

BASE_W = 0.6
BASE_D = 0.5
BODY_H = 1.1
TOP_H = 0.15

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


add_box("Body", BASE_W, BASE_D, BODY_H, (0.0, 0.0, BODY_H / 2.0), parts)

tilt = math.radians(15.0)
top_z = BODY_H + 0.02
add_box("SlantedTop", BASE_W - 0.05, BASE_D - 0.05, 0.04, (0.0, -0.03, top_z), parts, rot=(tilt, 0.0, 0.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Podium_AuditorioCentral_A"
mesh_obj.data.name = "SM_Podium_AuditorioCentral_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_Podium")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.32, 0.2, 0.12, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, BODY_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Podium_AuditorioCentral_A_00"
collision_obj.scale = (BASE_W, BASE_D, BODY_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\AuditorioCentral\\SM_Podium_AuditorioCentral_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
