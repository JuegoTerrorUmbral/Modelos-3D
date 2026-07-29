import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Monitor de signos vitales sobre poste con ruedas, sala de Simulacion
# (Medicina). Prop narrativo del Capitulo 8: "Monitores muestran
# nombres". Pantalla + poste + base con ruedas. Pivote en el piso,
# centrado en la base.

BASE_R = 0.20
BASE_H = 0.05
POLE_H = 1.10
SCREEN_W = 0.30
SCREEN_H = 0.22
SCREEN_THICK = 0.04

parts = []
screen_parts = []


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
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


add_cyl("Base", BASE_R, BASE_H, (0.0, 0.0, BASE_H / 2.0), parts)
add_cyl("Pole", 0.025, POLE_H, (0.0, 0.0, BASE_H + POLE_H / 2.0), parts)

screen_z = BASE_H + POLE_H + SCREEN_H / 2.0
add_box("ScreenBody", SCREEN_W, SCREEN_THICK, SCREEN_H, (0.0, 0.0, screen_z), parts)
add_box("ScreenDisplay", SCREEN_W - 0.02, 0.01, SCREEN_H - 0.02,
        (0.0, -SCREEN_THICK / 2.0 - 0.005, screen_z), screen_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
screen_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MedicalMonitor_Medicina_A"
mesh_obj.data.name = "SM_MedicalMonitor_Medicina_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_MedicalMonitorBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.86, 0.87, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.4

mat_screen = bpy.data.materials.new(name="M_Emit_MedicalMonitorScreen")
mat_screen.use_nodes = True
bsdf_s = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.05, 0.15, 0.1, 1.0)
    if "Emission Color" in bsdf_s.inputs:
        bsdf_s.inputs["Emission Color"].default_value = (0.15, 0.85, 0.35, 1.0)
        bsdf_s.inputs["Emission Strength"].default_value = 1.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_screen)

mesh = mesh_obj.data
screen_max_y = -SCREEN_THICK / 2.0
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < screen_max_y and cz > BASE_H + POLE_H:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (BASE_H + POLE_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MedicalMonitor_Medicina_A_00"
collision_obj.scale = (BASE_R * 2.0, BASE_R * 2.0, BASE_H + POLE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Medicina\\SM_MedicalMonitor_Medicina_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
