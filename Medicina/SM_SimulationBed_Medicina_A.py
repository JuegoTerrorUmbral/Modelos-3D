import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Camilla/cama de simulacion de la sala de Simulacion (Medicina).
# Capitulo 8: "Internos entran en un cuarto sin salida", "Maniquí
# reproduce mensajes de Nicolás" (el maniqui es un prop aparte,
# SM_Mannequin_Medicina_A, que se coloca encima). Marco metalico con
# ruedas, barandales laterales plegados hacia abajo y colchon. Pivote
# en el piso, centrado.

BED_LEN = 1.95
BED_W = 0.80
FRAME_H = 0.55
MATTRESS_THICK = 0.12
LEG_SIZE = 0.05
WHEEL_R = 0.05

parts = []
mattress_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


frame_top_z = FRAME_H
add_box("FrameTop", BED_LEN, BED_W, 0.05, (0.0, 0.0, frame_top_z - 0.025), parts)

leg_h = FRAME_H - WHEEL_R * 2.0
half_l = BED_LEN / 2.0 - LEG_SIZE / 2.0 - 0.05
half_w = BED_W / 2.0 - LEG_SIZE / 2.0 - 0.05
for lx in (-half_l, half_l):
    for ly in (-half_w, half_w):
        add_box("Leg_{}_{}".format(lx, ly), LEG_SIZE, LEG_SIZE, leg_h,
                (lx, ly, WHEEL_R * 2.0 + leg_h / 2.0), parts)
        add_cyl("Wheel_{}_{}".format(lx, ly), WHEEL_R, 0.04, (lx, ly, WHEEL_R), parts,
                rot=(1.5708, 0.0, 0.0))

rail_h = 0.20
rail_z = frame_top_z + rail_h / 2.0
for ry in (-BED_W / 2.0 + 0.02, BED_W / 2.0 - 0.02):
    add_box("Rail_{}".format(ry), BED_LEN * 0.6, 0.02, rail_h, (0.0, ry, rail_z), parts)

head_z = frame_top_z + 0.175
add_box("Headboard", 0.03, BED_W, 0.35, (-BED_LEN / 2.0 + 0.015, 0.0, head_z), parts)

mattress_z = frame_top_z + MATTRESS_THICK / 2.0
add_box("Mattress", BED_LEN - 0.05, BED_W - 0.05, MATTRESS_THICK, (0.0, 0.0, mattress_z), mattress_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
mattress_parts[0].select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SimulationBed_Medicina_A"
mesh_obj.data.name = "SM_SimulationBed_Medicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_SimulationBedFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.75, 0.76, 0.78, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.4
    bsdf_fr.inputs["Metallic"].default_value = 0.7

mat_mattress = bpy.data.materials.new(name="M_Fabric_SimulationBedMattress")
mat_mattress.use_nodes = True
bsdf_m = mat_mattress.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.82, 0.84, 0.85, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_mattress)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > frame_top_z + 0.001 and cz < frame_top_z + MATTRESS_THICK + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (frame_top_z + MATTRESS_THICK) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_SimulationBed_Medicina_A_00"
collision_obj.scale = (BED_LEN, BED_W, frame_top_z + MATTRESS_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_SimulationBed_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
