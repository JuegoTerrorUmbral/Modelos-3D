import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Autobus interno del campus (VEH-EXT-001), vehiculo del Capitulo 7.
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt: "Autobus
# interno: 9 a 11 m de largo; 2.50 m de ancho; 3.00 a 3.30 m de alto".
# Se eligio 10 x 2.50 x 3.15 m.)
# Carroceria en 2 cajas apiladas (cuerpo inferior + banda de
# ventanas), para poder asignarles materiales distintos (una sola caja
# primitiva no se puede dividir en materiales por poligono, ya que
# cada cara es un solo poligono). 2 ejes de ruedas. Pivote en el piso,
# centrado.

BUS_LEN = 10.0
BUS_W = 2.50
BUS_H = 3.15

WHEEL_RADIUS = 0.45
WHEEL_WIDTH = 0.25

LOWER_BODY_H = 1.60

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    target_list.append(obj)
    return obj


lower_center_z = WHEEL_RADIUS + LOWER_BODY_H / 2.0
add_box("LowerBody", BUS_LEN, BUS_W, LOWER_BODY_H, (0.0, 0.0, lower_center_z), parts)

window_band_h = BUS_H - (WHEEL_RADIUS + LOWER_BODY_H)
window_top_z = WHEEL_RADIUS + LOWER_BODY_H
window_center_z = window_top_z + window_band_h / 2.0
add_box("WindowBand", BUS_LEN - 0.4, BUS_W, window_band_h, (0.0, 0.0, window_center_z), parts)

axle_x = BUS_LEN / 2.0 - 1.5
wheel_y = BUS_W / 2.0 + WHEEL_WIDTH / 2.0 - 0.05
for ax in (-axle_x, axle_x):
    for sy in (-1, 1):
        wheel = add_cyl("Wheel_{}_{}".format(ax, sy), WHEEL_RADIUS, WHEEL_WIDTH,
                         (ax, sy * wheel_y, WHEEL_RADIUS), parts)
        wheel.rotation_euler[0] = 1.5708

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Bus_Exteriores_A"
mesh_obj.data.name = "SM_Bus_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Paint_BusBody")
mat_body.use_nodes = True
bsdf_bd = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_bd:
    bsdf_bd.inputs["Base Color"].default_value = (0.75, 0.15, 0.12, 1.0)
    bsdf_bd.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_bd.inputs:
        bsdf_bd.inputs["Metallic"].default_value = 0.2

mat_window = bpy.data.materials.new(name="M_Glass_BusWindow")
mat_window.use_nodes = True
bsdf_wn = mat_window.node_tree.nodes.get("Principled BSDF")
if bsdf_wn:
    bsdf_wn.inputs["Base Color"].default_value = (0.65, 0.75, 0.78, 1.0)
    bsdf_wn.inputs["Roughness"].default_value = 0.1

mat_wheel = bpy.data.materials.new(name="M_Rubber_BusWheel")
mat_wheel.use_nodes = True
bsdf_wh = mat_wheel.node_tree.nodes.get("Principled BSDF")
if bsdf_wh:
    bsdf_wh.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    bsdf_wh.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_window)
mesh_obj.data.materials.append(mat_wheel)

mesh = mesh_obj.data
window_min_z = window_top_z + 0.001
# Las ruedas quedan centradas en X=+-axle_x, con radio WHEEL_RADIUS;
# el cuerpo (LowerBody/WindowBand) es una sola caja de todo el largo,
# asi que sus caras laterales tienen centroide en X=0, lejos de las
# ruedas. Se identifica una rueda por estar cerca de alguno de los 2
# ejes en X (no por estar cerca de las puntas del bus, que es donde
# estaba el bug original).
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    near_axle = abs(abs(cx) - axle_x) < WHEEL_RADIUS + 0.05
    if near_axle and cz < WHEEL_RADIUS * 2.0 + 0.05:
        poly.material_index = 2
    elif cz > window_min_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, BUS_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Bus_Exteriores_A_00"
collision_obj.scale = (BUS_LEN, BUS_W, BUS_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_Bus_Exteriores_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
