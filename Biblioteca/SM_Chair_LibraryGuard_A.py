import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Silla de guarda / vigilancia (FUR-LIB-004 y FUR-LIB-006, mismo activo
# reutilizado en ambas salas). El intento anterior se descarto el
# 2026-07-12 por usar como referencia visual fotos externas de producto
# (sila.jpg, ruedas.jpg) que no se querian en la trazabilidad del
# proyecto. Esta version se modela solo con primitivas, sin ninguna
# referencia de imagen, y sin ruedas (silla de 4 patas fijas).
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion
# "SILLA DE OFICINA": ancho 0.55-0.70 m, profundidad 0.55-0.70 m,
# alto total 0.90-1.20 m.)

SEAT_W = 0.50
SEAT_D = 0.56
SEAT_THICK = 0.05
SEAT_H = 0.45

BACK_H = 0.48
BACK_THICK = 0.04

LEG_SIZE = 0.045

ARM_THICK = 0.04
ARM_LEN = 0.36
ARM_TOP_Z = SEAT_H + 0.20

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Seat", SEAT_W, SEAT_D, SEAT_THICK, (0.0, 0.0, SEAT_H), parts)

# el respaldo arranca en la cara SUPERIOR del asiento (no en su
# centro), para no hundirse ni solaparse con el volumen del asiento
seat_top_z = SEAT_H + SEAT_THICK / 2.0
back_y = -SEAT_D / 2.0 + 0.02
add_box("Back", SEAT_W, BACK_THICK, BACK_H, (0.0, back_y, seat_top_z + BACK_H / 2.0), parts)

half_w = SEAT_W / 2.0 - LEG_SIZE / 2.0 - 0.02
half_d = SEAT_D / 2.0 - LEG_SIZE / 2.0 - 0.02
for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
    add_box("Leg_{:02d}".format(i), LEG_SIZE, LEG_SIZE, SEAT_H,
            (sx * half_w, sy * half_d, SEAT_H / 2.0), parts)

for side in (-1.0, 1.0):
    arm_x = side * (SEAT_W / 2.0 + ARM_THICK / 2.0)
    add_box("Armrest_{}".format("L" if side < 0 else "R"),
            ARM_THICK, ARM_LEN, ARM_THICK, (arm_x, 0.02, ARM_TOP_Z), parts)
    # el soporte arranca en la cara SUPERIOR del asiento (no en su
    # centro), para no hundirse ni solaparse con el volumen del asiento
    support_bottom = SEAT_H + SEAT_THICK / 2.0
    add_box("ArmSupport_{}".format("L" if side < 0 else "R"),
            ARM_THICK, ARM_THICK, ARM_TOP_Z - support_bottom,
            (arm_x, 0.02, (support_bottom + ARM_TOP_Z) / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Chair_LibraryGuard_A"
mesh_obj.data.name = "SM_Chair_LibraryGuard_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_ChairFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_fr.inputs:
        bsdf_fr.inputs["Metallic"].default_value = 0.8

mat_seat = bpy.data.materials.new(name="M_Fabric_ChairSeat")
mat_seat.use_nodes = True
bsdf_st = mat_seat.node_tree.nodes.get("Principled BSDF")
if bsdf_st:
    bsdf_st.inputs["Base Color"].default_value = (0.10, 0.16, 0.28, 1.0)
    bsdf_st.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_seat)

mesh = mesh_obj.data
seat_z_min = SEAT_H - SEAT_THICK / 2.0 - 0.001
seat_z_max = SEAT_H + SEAT_THICK / 2.0 + 0.001
back_y_min = back_y - BACK_THICK / 2.0 - 0.001
back_y_max = back_y + BACK_THICK / 2.0 + 0.001
back_z_min = seat_top_z - 0.001
back_z_max = seat_top_z + BACK_H + 0.001

for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    is_seat = seat_z_min <= cz <= seat_z_max
    is_back = (back_y_min <= cy <= back_y_max) and (back_z_min <= cz <= back_z_max)
    if is_seat or is_back:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, ARM_TOP_Z / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Chair_LibraryGuard_A_00"
collision_obj.scale = (SEAT_W + 2.0 * ARM_THICK, SEAT_D, ARM_TOP_Z)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_Chair_LibraryGuard_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
