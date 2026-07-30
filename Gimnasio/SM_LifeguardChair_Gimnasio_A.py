import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Silla de salvavidas, Piscina Cubierta (Gimnasio). Prop narrativo del
# Capitulo 14: "Salvavidas mira desde el reflejo". Torre con escalera
# lateral, asiento elevado y respaldo. Pivote en el piso, centrado
# entre las patas.

TOWER_H = 1.6
SEAT_Z = TOWER_H
LEG_SPREAD = 0.6
SEAT_W = 0.5
SEAT_D = 0.45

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


leg_positions = [(-LEG_SPREAD / 2.0, -LEG_SPREAD / 2.0), (LEG_SPREAD / 2.0, -LEG_SPREAD / 2.0),
                 (-LEG_SPREAD / 2.0, LEG_SPREAD / 2.0), (LEG_SPREAD / 2.0, LEG_SPREAD / 2.0)]
for lx, ly in leg_positions:
    add_box("Leg_{}_{}".format(lx, ly), 0.06, 0.06, TOWER_H, (lx, ly, TOWER_H / 2.0), parts)

for i in range(4):
    rung_z = 0.3 + i * 0.35
    add_box("Rung_{:02d}".format(i), 0.4, 0.03, 0.03, (0.0, LEG_SPREAD / 2.0 + 0.3, rung_z), parts)

add_box("SeatCushion", SEAT_W, SEAT_D, 0.06, (0.0, 0.0, SEAT_Z + 0.03), parts)
add_box("Backrest", SEAT_W, 0.05, 0.4, (0.0, -SEAT_D / 2.0 + 0.025, SEAT_Z + 0.2 + 0.06), parts)
add_box("Armrest_L", 0.3, 0.04, 0.04, (-SEAT_W / 2.0 + 0.02, 0.0, SEAT_Z + 0.2), parts)
add_box("Armrest_R", 0.3, 0.04, 0.04, (SEAT_W / 2.0 - 0.02, 0.0, SEAT_Z + 0.2), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_LifeguardChair_Gimnasio_A"
mesh_obj.data.name = "SM_LifeguardChair_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_LifeguardChairFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.85, 0.85, 0.8, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.45
    bsdf_fr.inputs["Metallic"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)

total_h = SEAT_Z + 0.6
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, total_h / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_LifeguardChair_Gimnasio_A_00"
collision_obj.scale = (LEG_SPREAD + 0.1, LEG_SPREAD + 0.7, total_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_LifeguardChair_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
