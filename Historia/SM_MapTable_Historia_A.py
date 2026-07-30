import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mueble de mapas con gavetas planas, Mapoteca (Historia). Capitulo 13:
# "Mapas". Cajonera baja y ancha con un mapa extendido encima. Pivote
# en el piso, centrado.

CAB_W = 1.6
CAB_D = 1.1
CAB_H = 0.9
N_DRAWERS = 5

parts = []
map_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Body", CAB_W, CAB_D, CAB_H, (0.0, 0.0, CAB_H / 2.0), parts)

drawer_h = (CAB_H - 0.1) / N_DRAWERS
for i in range(N_DRAWERS):
    dz = 0.05 + drawer_h / 2.0 + drawer_h * i
    add_box("DrawerLine_{:02d}".format(i), CAB_W - 0.04, 0.01, 0.01,
            (0.0, -CAB_D / 2.0 - 0.005, dz + drawer_h / 2.0 - 0.005), parts)

map_z = CAB_H + 0.01
add_box("MapSheet", CAB_W - 0.15, CAB_D - 0.15, 0.01, (0.0, 0.0, map_z), map_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
map_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MapTable_Historia_A"
mesh_obj.data.name = "SM_MapTable_Historia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_MapTable")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.35, 0.24, 0.15, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.55

mat_map = bpy.data.materials.new(name="M_PLACEHOLDER_MapSheet")
mat_map.use_nodes = True
bsdf_m = mat_map.node_tree.nodes.get("Principled BSDF")
if bsdf_m:
    bsdf_m.inputs["Base Color"].default_value = (0.75, 0.68, 0.48, 1.0)
    bsdf_m.inputs["Roughness"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_map)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > CAB_H + 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, CAB_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MapTable_Historia_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Historia\\SM_MapTable_Historia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
