import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Pedestal de galeria con escultura abstracta pequeña, Galeria (Artes).
# Modulo repetible. Pivote en el piso, centrado.

PEDESTAL_W = 0.4
PEDESTAL_D = 0.4
PEDESTAL_H = 0.9

parts = []
sculpture_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_sphere(name, radius, loc, target_list, scale=(1.0, 1.0, 1.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Pedestal", PEDESTAL_W, PEDESTAL_D, PEDESTAL_H, (0.0, 0.0, PEDESTAL_H / 2.0), parts)

sculpt_z = PEDESTAL_H + 0.15
add_sphere("Sculpture_A", 0.12, (0.0, 0.0, sculpt_z), sculpture_parts, scale=(1.0, 0.6, 1.6))
add_sphere("Sculpture_B", 0.08, (0.05, 0.0, sculpt_z + 0.18), sculpture_parts, scale=(0.8, 0.8, 1.2))

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
pedestal_obj = parts[0]

bpy.ops.object.select_all(action='DESELECT')
for p in sculpture_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = sculpture_parts[0]
bpy.ops.object.join()
sculpture_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
pedestal_obj.select_set(True)
sculpture_obj.select_set(True)
bpy.context.view_layer.objects.active = pedestal_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_GalleryPedestal_Artes_A"
mesh_obj.data.name = "SM_GalleryPedestal_Artes_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_pedestal = bpy.data.materials.new(name="M_Paint_GalleryPedestal")
mat_pedestal.use_nodes = True
bsdf_p = mat_pedestal.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.95, 0.95, 0.93, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.6

mat_sculpture = bpy.data.materials.new(name="M_Bronze_GallerySculpture")
mat_sculpture.use_nodes = True
bsdf_s = mat_sculpture.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.35, 0.25, 0.12, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.35
    bsdf_s.inputs["Metallic"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_pedestal)
mesh_obj.data.materials.append(mat_sculpture)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > PEDESTAL_H + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, PEDESTAL_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_GalleryPedestal_Artes_A_00"
collision_obj.scale = (PEDESTAL_W, PEDESTAL_D, PEDESTAL_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Artes\\SM_GalleryPedestal_Artes_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
