import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Sofa de 3 plazas, Sala comun (Residencias). (Guia_Dimensiones seccion
# 9: "Sofa de tres plazas: 2.00 a 2.40 m; profundidad 0.80 a 1.00 m".)
# Pivote en el piso, centrado en el frente.

SOFA_W = 2.2
SOFA_D = 0.9
SEAT_H = 0.42
BACK_H = 0.45
ARM_W = 0.15
ARM_H = 0.6

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


seat_w = SOFA_W - ARM_W * 2.0
add_box("Seat", seat_w, SOFA_D, SEAT_H, (0.0, 0.0, SEAT_H / 2.0), parts)

back_z = SEAT_H + BACK_H / 2.0
add_box("Backrest", seat_w, 0.2, BACK_H, (0.0, -SOFA_D / 2.0 + 0.1, back_z), parts)

for ax in (-SOFA_W / 2.0 + ARM_W / 2.0, SOFA_W / 2.0 - ARM_W / 2.0):
    add_box("Armrest_{}".format(ax), ARM_W, SOFA_D, ARM_H, (ax, 0.0, ARM_H / 2.0), parts)

for cx in (-seat_w / 4.0, seat_w / 4.0):
    add_box("Cushion_{}".format(cx), seat_w / 2.0 - 0.05, SOFA_D - 0.1, 0.06,
            (cx, 0.0, SEAT_H + 0.03), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Sofa_Residencias_A"
mesh_obj.data.name = "SM_Sofa_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_fabric = bpy.data.materials.new(name="M_Fabric_Sofa")
mat_fabric.use_nodes = True
bsdf_f = mat_fabric.node_tree.nodes.get("Principled BSDF")
if bsdf_f:
    bsdf_f.inputs["Base Color"].default_value = (0.35, 0.4, 0.42, 1.0)
    bsdf_f.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_fabric)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (SEAT_H + BACK_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Sofa_Residencias_A_00"
collision_obj.scale = (SOFA_W, SOFA_D, SEAT_H + BACK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_Sofa_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
