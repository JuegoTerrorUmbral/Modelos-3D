import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Vehiculo utilitario del garaje de Mantenimiento (FUR-MAN-003).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 4:
# "Vehiculos se encienden".) Carrito tipo golf/utilitario: chasis + 4
# ruedas + asiento + arco/techo + platon de carga. Pivote en el piso.

CHASSIS_W = 1.20
CHASSIS_D = 2.20
CHASSIS_H = 0.45
WHEEL_RADIUS = 0.28
WHEEL_WIDTH = 0.15
SEAT_W = 0.45
SEAT_D = 0.45
SEAT_H = 0.45
BED_H = 0.35

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


def add_cyl(name, radius, depth, loc):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    parts.append(obj)
    return obj


add_box("Chassis", CHASSIS_W, CHASSIS_D, CHASSIS_H, (0.0, 0.0, WHEEL_RADIUS + CHASSIS_H / 2.0))

wheel_x = CHASSIS_W / 2.0 + WHEEL_WIDTH / 2.0 - 0.02
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    wheel = add_cyl("Wheel_{}_{}".format(sx, sy), WHEEL_RADIUS, WHEEL_WIDTH,
                     (sx * wheel_x, sy * (CHASSIS_D / 2.0 - WHEEL_RADIUS), WHEEL_RADIUS))
    wheel.rotation_euler[1] = 1.5708

front_y = -CHASSIS_D / 2.0 + 0.4
add_box("SeatCushion", SEAT_W, SEAT_D, 0.08,
        (0.0, front_y, WHEEL_RADIUS + CHASSIS_H + SEAT_H - 0.04))
add_box("SeatBack", SEAT_W, 0.06, 0.40,
        (0.0, front_y - SEAT_D / 2.0, WHEEL_RADIUS + CHASSIS_H + SEAT_H + 0.16))

for sx in (-1, 1):
    add_box("RollBar_{}".format(sx), 0.03, 0.03, 0.85,
            (sx * SEAT_W / 2.0, front_y - SEAT_D / 2.0,
             WHEEL_RADIUS + CHASSIS_H + SEAT_H + 0.40))
add_box("RoofBar", SEAT_W + 0.06, 0.03, 0.03,
        (0.0, front_y - SEAT_D / 2.0,
         WHEEL_RADIUS + CHASSIS_H + SEAT_H + 0.40 + 0.42))

bed_y = CHASSIS_D / 2.0 - 0.55
add_box("CargoBed", CHASSIS_W - 0.06, 1.0, BED_H,
        (0.0, bed_y, WHEEL_RADIUS + CHASSIS_H + BED_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_UtilityCart_Mantenimiento_A"
mesh_obj.data.name = "SM_UtilityCart_Mantenimiento_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Paint_UtilityCartBody")
mat_body.use_nodes = True
bsdf_bd = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_bd:
    bsdf_bd.inputs["Base Color"].default_value = (0.75, 0.55, 0.10, 1.0)
    bsdf_bd.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_bd.inputs:
        bsdf_bd.inputs["Metallic"].default_value = 0.2

mat_wheel = bpy.data.materials.new(name="M_Rubber_UtilityCartWheel")
mat_wheel.use_nodes = True
bsdf_wh = mat_wheel.node_tree.nodes.get("Principled BSDF")
if bsdf_wh:
    bsdf_wh.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    bsdf_wh.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_wheel)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    if abs(cx) > CHASSIS_W / 2.0 - 0.05:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(0.0, 0.0, (WHEEL_RADIUS * 2.0 + CHASSIS_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_UtilityCart_Mantenimiento_A_00"
collision_obj.scale = (CHASSIS_W + WHEEL_WIDTH, CHASSIS_D, WHEEL_RADIUS * 2.0 + CHASSIS_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Mantenimiento\\SM_UtilityCart_Mantenimiento_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
