import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Rack de servidores, sala de Servidores (Informatica). Gabinete alto
# con grilla de luces indicadoras. Modulo repetible. Pivote en el
# piso, centrado en el frente.

RACK_W = 0.6
RACK_D = 0.9
RACK_H = 2.0
N_ROWS = 8
N_COLS = 3

parts = []
light_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Body", RACK_W, RACK_D, RACK_H, (0.0, 0.0, RACK_H / 2.0), parts)

front_y = -RACK_D / 2.0 - 0.001
row_spacing = (RACK_H - 0.3) / N_ROWS
col_spacing = (RACK_W - 0.15) / (N_COLS - 1) if N_COLS > 1 else 0.0
for r in range(N_ROWS):
    lz = 0.3 + row_spacing * r
    for c in range(N_COLS):
        lx = -RACK_W / 2.0 + 0.075 + col_spacing * c
        add_box("Light_{:02d}_{:02d}".format(r, c), 0.02, 0.005, 0.02, (lx, front_y, lz), light_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in light_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = light_parts[0]
bpy.ops.object.join()
light_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
light_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ServerRack_Informatica_A"
mesh_obj.data.name = "SM_ServerRack_Informatica_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_ServerRackBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.4
    bsdf_b.inputs["Metallic"].default_value = 0.5

mat_light = bpy.data.materials.new(name="M_Emit_ServerRackLight")
mat_light.use_nodes = True
bsdf_l = mat_light.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.1, 0.9, 0.2, 1.0)
    if "Emission Color" in bsdf_l.inputs:
        bsdf_l.inputs["Emission Color"].default_value = (0.15, 0.9, 0.25, 1.0)
        bsdf_l.inputs["Emission Strength"].default_value = 2.0

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_light)

mesh = mesh_obj.data
light_threshold_y = -RACK_D / 2.0 - 0.0005
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < light_threshold_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, RACK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ServerRack_Informatica_A_00"
collision_obj.scale = (RACK_W, RACK_D, RACK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Informatica\\SM_ServerRack_Informatica_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
