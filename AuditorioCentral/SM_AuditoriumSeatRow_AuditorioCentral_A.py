import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Fila de butacas de la Sala del Auditorio Central. Capitulo 12:
# "Publico de 1974" (audiencia sentada llenando las filas). Fila de 6
# asientos con respaldo, modulo repetible. Pivote en el piso, centrado
# en el frente de la fila.

N_SEATS = 6
SEAT_W = 0.55
SEAT_D = 0.55
SEAT_H = 0.45
SEAT_THICK = 0.08
BACK_H = 0.55

ROW_W = N_SEATS * SEAT_W

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


seat_top_z = SEAT_H
add_box("SeatBase", ROW_W, SEAT_D, SEAT_THICK, (0.0, 0.0, seat_top_z - SEAT_THICK / 2.0), parts)

back_z = seat_top_z + BACK_H / 2.0
add_box("Backrest", ROW_W, 0.06, BACK_H, (0.0, -SEAT_D / 2.0 + 0.03, back_z), parts)

leg_h = seat_top_z - SEAT_THICK
for i in range(N_SEATS + 1):
    leg_x = -ROW_W / 2.0 + SEAT_W * i
    add_box("Leg_{:02d}".format(i), 0.04, SEAT_D, leg_h, (leg_x, 0.0, leg_h / 2.0), parts)

for i in range(N_SEATS - 1):
    div_x = -ROW_W / 2.0 + SEAT_W * (i + 1)
    add_box("ArmDivider_{:02d}".format(i), 0.04, SEAT_D - 0.1, 0.10,
            (div_x, 0.0, seat_top_z + 0.05), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_AuditoriumSeatRow_AuditorioCentral_A"
mesh_obj.data.name = "SM_AuditoriumSeatRow_AuditorioCentral_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_AuditorioCentralSeatFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.25, 0.18, 0.12, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5

mat_cushion = bpy.data.materials.new(name="M_Fabric_AuditorioCentralSeatCushion")
mat_cushion.use_nodes = True
bsdf_c = mat_cushion.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.35, 0.05, 0.08, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_cushion)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if seat_top_z - SEAT_THICK - 0.001 < cz < seat_top_z + 0.001:
        poly.material_index = 1
    elif cy < -SEAT_D / 2.0 + 0.08 and cz > seat_top_z - 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (seat_top_z + BACK_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_AuditoriumSeatRow_AuditorioCentral_A_00"
collision_obj.scale = (ROW_W, SEAT_D, seat_top_z + BACK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\AuditorioCentral\\SM_AuditoriumSeatRow_AuditorioCentral_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
