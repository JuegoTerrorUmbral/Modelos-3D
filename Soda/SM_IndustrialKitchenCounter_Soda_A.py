import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Linea de cocina industrial, Cocina de la Soda independiente
# (seccion 10.14). Mueble de acero inoxidable con 4 hornillas, campana
# de extraccion superior y una olla grande. Modulo repetible. Pivote
# en el piso, centrado en el frente.

W = 3.0
D = 0.75
H = 0.9
TOP_THICK = 0.04
HOOD_W = 3.0
HOOD_H = 0.4

parts = []
burner_parts = []
pot_parts = []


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


top_z = H - TOP_THICK / 2.0
add_box("Cabinet", W, D, H, (0.0, 0.0, H / 2.0), parts)
add_box("Countertop", W, D, TOP_THICK, (0.0, 0.0, top_z), parts)

hood_z = H + 1.4
add_box("Hood", HOOD_W, D + 0.1, HOOD_H, (0.0, 0.0, hood_z), parts)
add_box("HoodDuct", 0.4, 0.4, 0.6, (0.0, 0.0, hood_z + HOOD_H / 2.0 + 0.3), parts)

burner_spacing = (W - 0.6) / 3.0
for i in range(4):
    bx = -W / 2.0 + 0.3 + burner_spacing * i
    add_cyl("Burner_{:02d}".format(i), 0.13, 0.01, (bx, 0.0, H + 0.005), burner_parts)

pot_x = -W / 2.0 + 0.3
add_cyl("PotBody", 0.22, 0.35, (pot_x, 0.0, H + 0.175), pot_parts)
add_cyl("PotHandle_L", 0.02, 0.1, (pot_x - 0.24, 0.0, H + 0.3), pot_parts)
add_cyl("PotHandle_R", 0.02, 0.1, (pot_x + 0.24, 0.0, H + 0.3), pot_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in burner_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = burner_parts[0]
bpy.ops.object.join()
burner_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in pot_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = pot_parts[0]
bpy.ops.object.join()
pot_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
burner_obj.select_set(True)
pot_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_IndustrialKitchenCounter_Soda_A"
mesh_obj.data.name = "SM_IndustrialKitchenCounter_Soda_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_steel = bpy.data.materials.new(name="M_Metal_IndustrialKitchenSteel")
mat_steel.use_nodes = True
bsdf_s = mat_steel.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.7, 0.71, 0.72, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.3
    bsdf_s.inputs["Metallic"].default_value = 0.85

mat_burner = bpy.data.materials.new(name="M_Metal_IndustrialKitchenBurner")
mat_burner.use_nodes = True
bsdf_b = mat_burner.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.08, 0.08, 0.08, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.5
    bsdf_b.inputs["Metallic"].default_value = 0.4

mat_pot = bpy.data.materials.new(name="M_Metal_IndustrialKitchenPot")
mat_pot.use_nodes = True
bsdf_p = mat_pot.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.4
    bsdf_p.inputs["Metallic"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_steel)
mesh_obj.data.materials.append(mat_burner)
mesh_obj.data.materials.append(mat_pot)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    is_pot = abs(cx - pot_x) < 0.26 and cz > H + 0.001
    if is_pot:
        poly.material_index = 2
    elif cz > H + 0.001:
        is_burner = False
        for i in range(4):
            bx = -W / 2.0 + 0.3 + burner_spacing * i
            if abs(cx - bx) < 0.15 and abs(cy) < 0.15:
                is_burner = True
                break
        if is_burner:
            poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_IndustrialKitchenCounter_Soda_A_00"
collision_obj.scale = (W, D, H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Soda\\SM_IndustrialKitchenCounter_Soda_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
