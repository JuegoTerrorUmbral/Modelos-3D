import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Set de bandejas para "personas ausentes" (PRP-GEN-001), Soda de
# Estudios Generales. Prop narrativo: bandejas servidas sobre una mesa
# sin nadie sentado (Proyecto_Memoria_Definitivo..., Noche 1, Soda).
# Bandeja estandar de cafeteria: 0.45 x 0.35 m, borde de 0.02 m.
# Pivote en el piso bajo el centro del set, para apoyarse directo sobre
# una mesa (SM_DiningSet_Soda_A, tapa en Z=0.75 local de la mesa).

TRAY_W = 0.45
TRAY_D = 0.35
TRAY_THICK = 0.015
RIM_H = 0.02
RIM_TH = 0.015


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


tray_positions = [
    (-0.30, 0.0, 0.0),
    (0.30, 0.10, 8.0),
    (0.02, -0.28, -12.0),
]

all_trays = []
for idx, (tx, ty, tangle) in enumerate(tray_positions):
    tray_parts = []
    add_box("TrayBase_{:02d}".format(idx), TRAY_W, TRAY_D, TRAY_THICK,
            (0.0, 0.0, TRAY_THICK / 2.0), tray_parts)
    add_box("Rim_F_{:02d}".format(idx), TRAY_W, RIM_TH, RIM_H,
            (0.0, TRAY_D / 2.0 - RIM_TH / 2.0, RIM_H / 2.0), tray_parts)
    add_box("Rim_B_{:02d}".format(idx), TRAY_W, RIM_TH, RIM_H,
            (0.0, -TRAY_D / 2.0 + RIM_TH / 2.0, RIM_H / 2.0), tray_parts)
    add_box("Rim_L_{:02d}".format(idx), RIM_TH, TRAY_D, RIM_H,
            (-TRAY_W / 2.0 + RIM_TH / 2.0, 0.0, RIM_H / 2.0), tray_parts)
    add_box("Rim_R_{:02d}".format(idx), RIM_TH, TRAY_D, RIM_H,
            (TRAY_W / 2.0 - RIM_TH / 2.0, 0.0, RIM_H / 2.0), tray_parts)
    # un plato y un vaso encima, para que se lea como comida servida
    add_cyl("Plate_{:02d}".format(idx), 0.11, 0.015, (-0.06, 0.0, RIM_H + 0.0075), tray_parts)
    add_cyl("Cup_{:02d}".format(idx), 0.035, 0.09, (0.13, 0.08, RIM_H + 0.045), tray_parts)

    bpy.ops.object.select_all(action='DESELECT')
    for o in tray_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = tray_parts[0]
    bpy.ops.object.join()
    tray = bpy.context.active_object
    tray.name = "Tray_{:02d}".format(idx)

    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    tray.rotation_euler[2] = math.radians(tangle)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    tray.location = (tx, ty, 0.0)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    all_trays.append(tray)

bpy.ops.object.select_all(action='DESELECT')
for t in all_trays:
    t.select_set(True)
bpy.context.view_layer.objects.active = all_trays[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_TraySet_Soda_A"
mesh_obj.data.name = "SM_TraySet_Soda_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_tray = bpy.data.materials.new(name="M_Plastic_TraySoda")
mat_tray.use_nodes = True
bsdf_tr = mat_tray.node_tree.nodes.get("Principled BSDF")
if bsdf_tr:
    bsdf_tr.inputs["Base Color"].default_value = (0.55, 0.35, 0.15, 1.0)
    bsdf_tr.inputs["Roughness"].default_value = 0.55

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_tray)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.05))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_TraySet_Soda_A_00"
collision_obj.scale = (0.85, 0.75, 0.10)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_TraySet_Soda_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
