import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Rack de equipo deportivo, nave principal del Gimnasio. Prop
# narrativo del Capitulo 14: "Equipo inmovil" que luego "comienza a
# seguir" al grupo. Estante con pelotas (esferas) y conos apilados.
# Pivote en el piso, centrado en el frente.

RACK_W = 1.8
RACK_D = 0.5
RACK_H = 1.6
N_SHELVES = 3

parts = []
ball_parts = []
cone_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


def add_cone(name, radius, depth, loc, target_list):
    bpy.ops.mesh.primitive_cone_add(radius1=radius, radius2=0.02, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


half_w = RACK_W / 2.0 - 0.02
add_box("SideLeft", 0.04, RACK_D, RACK_H, (-half_w, 0.0, RACK_H / 2.0), parts)
add_box("SideRight", 0.04, RACK_D, RACK_H, (half_w, 0.0, RACK_H / 2.0), parts)

shelf_spacing = RACK_H / N_SHELVES
shelf_zs = []
for i in range(N_SHELVES + 1):
    sz = shelf_spacing * i
    shelf_zs.append(sz)
    add_box("Shelf_{:02d}".format(i), RACK_W - 0.04, RACK_D - 0.04, 0.03, (0.0, 0.0, sz), parts)

ball_r = 0.11
for i in range(4):
    bx = -RACK_W / 2.0 + 0.25 + i * 0.4
    add_sphere("Ball_{:02d}".format(i), ball_r, (bx, 0.0, shelf_zs[1] + ball_r + 0.02), ball_parts)

cone_h = 0.3
for i in range(3):
    cx = -RACK_W / 2.0 + 0.3 + i * 0.5
    add_cone("Cone_{:02d}".format(i), 0.12, cone_h, (cx, 0.0, shelf_zs[2] + cone_h / 2.0 + 0.02), cone_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
rack_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in ball_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = ball_parts[0]
bpy.ops.object.join()
ball_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in cone_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = cone_parts[0]
bpy.ops.object.join()
cone_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
rack_obj.select_set(True)
ball_obj.select_set(True)
cone_obj.select_set(True)
bpy.context.view_layer.objects.active = rack_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SportsEquipmentRack_Gimnasio_A"
mesh_obj.data.name = "SM_SportsEquipmentRack_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_rack = bpy.data.materials.new(name="M_Metal_SportsEquipmentRack")
mat_rack.use_nodes = True
bsdf_r = mat_rack.node_tree.nodes.get("Principled BSDF")
if bsdf_r:
    bsdf_r.inputs["Base Color"].default_value = (0.3, 0.3, 0.32, 1.0)
    bsdf_r.inputs["Roughness"].default_value = 0.5
    bsdf_r.inputs["Metallic"].default_value = 0.5

mat_ball = bpy.data.materials.new(name="M_Rubber_SportsBall")
mat_ball.use_nodes = True
bsdf_b = mat_ball.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.75, 0.35, 0.1, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.6

mat_cone = bpy.data.materials.new(name="M_Plastic_SportsCone")
mat_cone.use_nodes = True
bsdf_c = mat_cone.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.85, 0.4, 0.05, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_rack)
mesh_obj.data.materials.append(mat_ball)
mesh_obj.data.materials.append(mat_cone)

mesh = mesh_obj.data
ball_row_min = shelf_zs[1]
ball_row_max = shelf_zs[2]
cone_row_min = shelf_zs[2]
inner_x_limit = RACK_W / 2.0 - 0.1
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx) > inner_x_limit:
        continue
    if ball_row_min + 0.05 < cz < ball_row_max - 0.02:
        poly.material_index = 1
    elif cz > cone_row_min + 0.05:
        poly.material_index = 2

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, RACK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_SportsEquipmentRack_Gimnasio_A_00"
collision_obj.scale = (RACK_W, RACK_D, RACK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_SportsEquipmentRack_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
