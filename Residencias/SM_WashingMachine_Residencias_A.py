import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Lavadora, Lavanderia (Residencias). Cuerpo con puerta circular de
# vidrio y panel de control. Modulo repetible. Pivote en el piso,
# centrado en el frente.

W = 0.6
D = 0.6
H = 0.85
DOOR_R = 0.2

parts = []
door_parts = []
panel_parts = []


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


add_box("Body", W, D, H, (0.0, 0.0, H / 2.0), parts)

door_z = H * 0.42
add_cyl("Door", DOOR_R, 0.03, (0.0, -D / 2.0 - 0.015, door_z), door_parts, rot=(1.5708, 0.0, 0.0))

panel_z = H - 0.1
add_box("ControlPanel", W - 0.1, 0.02, 0.12, (0.0, -D / 2.0 - 0.01, panel_z), panel_parts)

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
body_obj = parts[0]

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
door_parts[0].select_set(True)
panel_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_WashingMachine_Residencias_A"
mesh_obj.data.name = "SM_WashingMachine_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_WashingMachineBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.88, 0.88, 0.86, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.4

mat_door = bpy.data.materials.new(name="M_Glass_WashingMachineDoor")
mat_door.use_nodes = True
bsdf_d = mat_door.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.1, 0.12, 0.13, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.15
    if "Transmission Weight" in bsdf_d.inputs:
        bsdf_d.inputs["Transmission Weight"].default_value = 0.3

mat_panel = bpy.data.materials.new(name="M_Metal_WashingMachinePanel")
mat_panel.use_nodes = True
bsdf_p = mat_panel.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.6, 0.6, 0.62, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.35
    bsdf_p.inputs["Metallic"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_door)
mesh_obj.data.materials.append(mat_panel)

mesh = mesh_obj.data
door_min_y = -D / 2.0 - 0.005
panel_min_z = panel_z - 0.07
panel_max_z = panel_z + 0.07
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < door_min_y:
        if panel_min_z < cz < panel_max_z and cz > door_z + DOOR_R:
            poly.material_index = 2
        else:
            poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_WashingMachine_Residencias_A_00"
collision_obj.scale = (W, D, H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_WashingMachine_Residencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
