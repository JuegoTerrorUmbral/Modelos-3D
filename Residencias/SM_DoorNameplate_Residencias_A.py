import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Placa de nombre de puerta, Residencias. Prop narrativo del Capitulo
# 15: "Sus puertas tienen nombres conocidos" (el texto/nombre grabado
# es contenido dinamico de arte final, pendiente). Placa metalica con
# marco y un pequeño portarretrato para foto. Modulo repetible. Pivote
# en el punto de montaje sobre la puerta (Z=0, en la superficie de la
# puerta), la placa sobresale ligeramente hacia el jugador.

PLATE_W = 0.18
PLATE_H = 0.06
PLATE_THICK = 0.01
FRAME_BORDER = 0.008

parts = []
face_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Frame", PLATE_W, PLATE_THICK, PLATE_H, (0.0, 0.0, 0.0), parts)
add_box("Face", PLATE_W - FRAME_BORDER * 2.0, 0.004, PLATE_H - FRAME_BORDER * 2.0,
        (0.0, -PLATE_THICK / 2.0 - 0.002, 0.0), face_parts)

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
frame_obj = parts[0]

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
face_parts[0].select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_DoorNameplate_Residencias_A"
mesh_obj.data.name = "SM_DoorNameplate_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_DoorNameplateFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.65, 0.55, 0.3, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.35
    bsdf_fr.inputs["Metallic"].default_value = 0.8

mat_face = bpy.data.materials.new(name="M_PLACEHOLDER_DoorNameplateText")
mat_face.use_nodes = True
bsdf_fc = mat_face.node_tree.nodes.get("Principled BSDF")
if bsdf_fc:
    bsdf_fc.inputs["Base Color"].default_value = (0.92, 0.9, 0.85, 1.0)
    bsdf_fc.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_face)

mesh = mesh_obj.data
face_max_y = -PLATE_THICK / 2.0
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < face_max_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_DoorNameplate_Residencias_A_00"
collision_obj.scale = (PLATE_W, 0.03, PLATE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_DoorNameplate_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
