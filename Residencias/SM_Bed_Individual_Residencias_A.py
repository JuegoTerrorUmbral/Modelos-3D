import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Cama individual, Habitacion Individual (Residencias). (Guia_Dimensiones
# seccion 9: "Cama individual: 1.00 x 1.90 m".) Capitulo 15: la
# habitacion "reproduce la infancia del protagonista" -- esta es
# mobiliario generico repetible, los objetos personales especificos
# son props aparte pendientes. Pivote en el piso, centrado.

BED_W = 1.0
BED_LEN = 1.9
FRAME_H = 0.35
MATTRESS_THICK = 0.15
PILLOW_W = 0.5
PILLOW_D = 0.35
PILLOW_H = 0.1

parts = []
mattress_parts = []
pillow_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Frame", BED_W, BED_LEN, FRAME_H, (0.0, 0.0, FRAME_H / 2.0), parts)
add_box("Headboard", BED_W, 0.05, 0.6, (0.0, -BED_LEN / 2.0 + 0.025, 0.3), parts)

mattress_z = FRAME_H + MATTRESS_THICK / 2.0
add_box("Mattress", BED_W - 0.05, BED_LEN - 0.1, MATTRESS_THICK, (0.0, 0.0, mattress_z), mattress_parts)

pillow_z = FRAME_H + MATTRESS_THICK + PILLOW_H / 2.0
add_box("Pillow", PILLOW_W, PILLOW_D, PILLOW_H,
        (0.0, -BED_LEN / 2.0 + 0.3, pillow_z), pillow_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
mattress_parts[0].select_set(True)
pillow_parts[0].select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Bed_Individual_Residencias_A"
mesh_obj.data.name = "SM_Bed_Individual_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Wood_BedIndividualFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.4, 0.28, 0.18, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.55

mat_mattress = bpy.data.materials.new(name="M_Fabric_BedIndividualMattress")
mat_mattress.use_nodes = True
bsdf_m = mat_mattress.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.85, 0.85, 0.82, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_mattress)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > FRAME_H + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FRAME_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Bed_Individual_Residencias_A_00"
collision_obj.scale = (BED_W, BED_LEN, FRAME_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_Bed_Individual_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
