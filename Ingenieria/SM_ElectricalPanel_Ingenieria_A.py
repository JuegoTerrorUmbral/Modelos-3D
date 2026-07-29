import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Panel electrico de pared del laboratorio de electrica de Ingenieria
# (FUR-ING-004). Caja + puerta + rejilla de interruptores (4x3).
# Pivote en el piso, cara trasera contra la pared (Y=0).

BOX_W = 0.60
BOX_D = 0.15
BOX_H = 0.90
CENTER_Z = 1.60
DOOR_MARGIN = 0.02
N_ROWS = 4
N_COLS = 3

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


add_box("Box", BOX_W, BOX_D, BOX_H, (0.0, BOX_D / 2.0, CENTER_Z))
door_w = BOX_W - DOOR_MARGIN * 2.0
door_h = BOX_H - DOOR_MARGIN * 2.0
add_box("Door", door_w, 0.01, door_h, (0.0, BOX_D + 0.005, CENTER_Z))

sw_w = door_w / (N_COLS * 2.2)
sw_h = door_h / (N_ROWS * 2.2)
for r in range(N_ROWS):
    for c in range(N_COLS):
        sx = (c - (N_COLS - 1) / 2.0) * (door_w / N_COLS)
        sz = CENTER_Z + (r - (N_ROWS - 1) / 2.0) * (door_h / N_ROWS)
        add_box("Switch_{}_{}".format(r, c), sw_w, 0.015, sw_h, (sx, BOX_D + 0.012, sz))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ElectricalPanel_Ingenieria_A"
mesh_obj.data.name = "SM_ElectricalPanel_Ingenieria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_box = bpy.data.materials.new(name="M_Metal_ElectricalPanelBox")
mat_box.use_nodes = True
bsdf_bx = mat_box.node_tree.nodes.get("Principled BSDF")
if bsdf_bx:
    bsdf_bx.inputs["Base Color"].default_value = (0.65, 0.15, 0.12, 1.0)
    bsdf_bx.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_bx.inputs:
        bsdf_bx.inputs["Metallic"].default_value = 0.3

mat_door = bpy.data.materials.new(name="M_Metal_ElectricalPanelDoor")
mat_door.use_nodes = True
bsdf_dr = mat_door.node_tree.nodes.get("Principled BSDF")
if bsdf_dr:
    bsdf_dr.inputs["Base Color"].default_value = (0.75, 0.74, 0.70, 1.0)
    bsdf_dr.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_dr.inputs:
        bsdf_dr.inputs["Metallic"].default_value = 0.4

mat_switch = bpy.data.materials.new(name="M_Plastic_ElectricalPanelSwitch")
mat_switch.use_nodes = True
bsdf_sw = mat_switch.node_tree.nodes.get("Principled BSDF")
if bsdf_sw:
    bsdf_sw.inputs["Base Color"].default_value = (0.08, 0.08, 0.08, 1.0)
    bsdf_sw.inputs["Roughness"].default_value = 0.35

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_box)
mesh_obj.data.materials.append(mat_door)
mesh_obj.data.materials.append(mat_switch)

mesh = mesh_obj.data
door_min_y = BOX_D + 0.001
switch_min_y = BOX_D + 0.011
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy > switch_min_y:
        poly.material_index = 2
    elif cy > door_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, BOX_D / 2.0, CENTER_Z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ElectricalPanel_Ingenieria_A_00"
collision_obj.scale = (BOX_W, BOX_D + 0.03, BOX_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_ElectricalPanel_Ingenieria_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
