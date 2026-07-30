import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Pedestal de trabajo del taller de Escultura (Artes). Prop narrativo
# central del Capitulo 11: "Escultura nueva copia la postura del
# jugador" -- la escultura que aparece/cambia es logica de gameplay en
# Unreal (contenido dinamico), asi que aqui solo se modela el pedestal
# vacio con un bloque de piedra sin tallar al lado, listo para recibir
# la escultura generada. Pivote en el piso, centrado en el pedestal.

PEDESTAL_W = 0.5
PEDESTAL_D = 0.5
PEDESTAL_H = 0.85
BLOCK_SIZE = 0.6

parts = []
block_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Pedestal", PEDESTAL_W, PEDESTAL_D, PEDESTAL_H, (0.0, 0.0, PEDESTAL_H / 2.0), parts)

block_x = PEDESTAL_W / 2.0 + BLOCK_SIZE / 2.0 + 0.4
add_box("StoneBlock", BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, (block_x, 0.0, BLOCK_SIZE / 2.0), block_parts)

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
pedestal_obj = parts[0]

bpy.ops.object.select_all(action='DESELECT')
pedestal_obj.select_set(True)
block_parts[0].select_set(True)
bpy.context.view_layer.objects.active = pedestal_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SculpturePedestal_Artes_A"
mesh_obj.data.name = "SM_SculpturePedestal_Artes_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_pedestal = bpy.data.materials.new(name="M_Wood_SculpturePedestal")
mat_pedestal.use_nodes = True
bsdf_p = mat_pedestal.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.4, 0.28, 0.18, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.6

mat_stone = bpy.data.materials.new(name="M_Stone_SculptureBlock")
mat_stone.use_nodes = True
bsdf_s = mat_stone.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.72, 0.71, 0.68, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_pedestal)
mesh_obj.data.materials.append(mat_stone)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    if cx > PEDESTAL_W / 2.0 + 0.05:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, PEDESTAL_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_SculpturePedestal_Artes_A_00"
collision_obj.scale = (PEDESTAL_W, PEDESTAL_D, PEDESTAL_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Artes\\SM_SculpturePedestal_Artes_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
