import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Vitrina de especimenes de Biologia (Ciencias). Cuerpo de madera con
# frente de vidrio y 3 estantes con frascos de especimenes. Pivote en
# el piso, centrado en el frente.

CAB_W = 1.0
CAB_D = 0.40
CAB_H = 2.0
N_SHELVES = 3
JARS_PER_SHELF = 4

parts = []
glass_parts = []
jar_parts = []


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


add_box("Back", CAB_W, 0.03, CAB_H, (0.0, CAB_D / 2.0 - 0.015, CAB_H / 2.0), parts)
add_box("SideLeft", 0.03, CAB_D, CAB_H, (-CAB_W / 2.0 + 0.015, 0.0, CAB_H / 2.0), parts)
add_box("SideRight", 0.03, CAB_D, CAB_H, (CAB_W / 2.0 - 0.015, 0.0, CAB_H / 2.0), parts)
add_box("Top", CAB_W, CAB_D, 0.03, (0.0, 0.0, CAB_H - 0.015), parts)
add_box("Bottom", CAB_W, CAB_D, 0.03, (0.0, 0.0, 0.015), parts)

shelf_spacing = (CAB_H - 0.2) / (N_SHELVES + 1)
shelf_zs = []
for i in range(N_SHELVES):
    shelf_z = 0.15 + shelf_spacing * (i + 1)
    shelf_zs.append(shelf_z)
    add_box("Shelf_{:02d}".format(i), CAB_W - 0.06, CAB_D - 0.06, 0.02, (0.0, 0.0, shelf_z), parts)

add_box("Glass", CAB_W - 0.04, 0.015, CAB_H - 0.06,
        (0.0, -CAB_D / 2.0 + 0.01, CAB_H / 2.0), glass_parts)

jar_spacing = (CAB_W - 0.2) / (JARS_PER_SHELF - 1) if JARS_PER_SHELF > 1 else 0.0
for si, shelf_z in enumerate(shelf_zs):
    jar_z = shelf_z + 0.01 + 0.08
    for ji in range(JARS_PER_SHELF):
        jar_x = -CAB_W / 2.0 + 0.1 + jar_spacing * ji
        add_cyl("Jar_{:02d}_{:02d}".format(si, ji), 0.04, 0.16, (jar_x, 0.0, jar_z), jar_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in jar_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = jar_parts[0]
bpy.ops.object.join()
jar_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
jar_obj.select_set(True)
glass_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SpecimenCabinet_Ciencias_A"
mesh_obj.data.name = "SM_SpecimenCabinet_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_SpecimenCabinet")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.35, 0.24, 0.15, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.6

mat_glass = bpy.data.materials.new(name="M_Glass_SpecimenCabinetFront")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.8, 0.88, 0.9, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.08
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.85

mat_jar = bpy.data.materials.new(name="M_Glass_SpecimenJar")
mat_jar.use_nodes = True
bsdf_j = mat_jar.node_tree.nodes.get("Principled BSDF")
if bsdf_j:
    bsdf_j.inputs["Base Color"].default_value = (0.55, 0.7, 0.55, 1.0)
    bsdf_j.inputs["Roughness"].default_value = 0.15
    if "Transmission Weight" in bsdf_j.inputs:
        bsdf_j.inputs["Transmission Weight"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_glass)
mesh_obj.data.materials.append(mat_jar)

mesh = mesh_obj.data
glass_min_y = -CAB_D / 2.0
glass_max_y = -CAB_D / 2.0 + 0.03
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    is_jar = False
    for shelf_z in shelf_zs:
        if abs(cz - (shelf_z + 0.01 + 0.08)) < 0.075:
            is_jar = True
            break
    if is_jar and abs(cy) < 0.05:
        poly.material_index = 2
    elif glass_min_y <= cy <= glass_max_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, CAB_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_SpecimenCabinet_Ciencias_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_SpecimenCabinet_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
