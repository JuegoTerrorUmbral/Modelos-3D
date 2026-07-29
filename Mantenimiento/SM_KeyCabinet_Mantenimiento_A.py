import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Gabinete de llaves del cuarto de llaves de Mantenimiento
# (FUR-MAN-004). Aqui el Tecnico Nocturno entrega la llave antigua
# (Capitulo 4). Caja de pared + puerta + manija. Pivote en el piso,
# cara trasera contra la pared (Y=0).

BOX_W = 0.40
BOX_D = 0.10
BOX_H = 0.30
CENTER_Z = 1.50
DOOR_MARGIN = 0.02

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


add_box("Box", BOX_W, BOX_D, BOX_H, (0.0, BOX_D / 2.0, CENTER_Z), parts)
door_w = BOX_W - DOOR_MARGIN * 2.0
door_h = BOX_H - DOOR_MARGIN * 2.0
add_box("Door", door_w, 0.01, door_h, (0.0, BOX_D + 0.005, CENTER_Z), parts)
handle = add_cyl("Handle", 0.008, 0.03, (BOX_W * 0.3, BOX_D + 0.02, CENTER_Z), parts)
handle.rotation_euler[0] = 1.5708

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_KeyCabinet_Mantenimiento_A"
mesh_obj.data.name = "SM_KeyCabinet_Mantenimiento_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_box = bpy.data.materials.new(name="M_Metal_KeyCabinetBox")
mat_box.use_nodes = True
bsdf_bx = mat_box.node_tree.nodes.get("Principled BSDF")
if bsdf_bx:
    bsdf_bx.inputs["Base Color"].default_value = (0.30, 0.30, 0.32, 1.0)
    bsdf_bx.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_bx.inputs:
        bsdf_bx.inputs["Metallic"].default_value = 0.5

mat_door = bpy.data.materials.new(name="M_Metal_KeyCabinetDoor")
mat_door.use_nodes = True
bsdf_dr = mat_door.node_tree.nodes.get("Principled BSDF")
if bsdf_dr:
    bsdf_dr.inputs["Base Color"].default_value = (0.55, 0.55, 0.58, 1.0)
    bsdf_dr.inputs["Roughness"].default_value = 0.35
    if "Metallic" in bsdf_dr.inputs:
        bsdf_dr.inputs["Metallic"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_box)
mesh_obj.data.materials.append(mat_door)

mesh = mesh_obj.data
door_min_y = BOX_D + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy > door_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, BOX_D / 2.0, CENTER_Z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_KeyCabinet_Mantenimiento_A_00"
collision_obj.scale = (BOX_W, BOX_D + 0.03, BOX_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Mantenimiento\\SM_KeyCabinet_Mantenimiento_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
