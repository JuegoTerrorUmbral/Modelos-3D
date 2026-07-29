import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Estanteria de secado y almacenamiento del Herbario (Ciencias). Marco
# abierto de madera con 5 bandejas planas para especimenes prensados.
# Pivote en el piso, centrado.

SHELF_W = 1.2
SHELF_D = 0.6
SHELF_H = 1.8
N_TRAYS = 5
POST_SIZE = 0.05
TRAY_THICK = 0.02

parts = []
paper_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


half_w = SHELF_W / 2.0 - POST_SIZE / 2.0
half_d = SHELF_D / 2.0 - POST_SIZE / 2.0
for px in (-half_w, half_w):
    for py in (-half_d, half_d):
        add_box("Post_{}_{}".format(px, py), POST_SIZE, POST_SIZE, SHELF_H, (px, py, SHELF_H / 2.0), parts)

tray_spacing = SHELF_H / (N_TRAYS + 1)
tray_zs = []
for i in range(N_TRAYS):
    tray_z = tray_spacing * (i + 1)
    tray_zs.append(tray_z)
    add_box("Tray_{:02d}".format(i), SHELF_W - 0.05, SHELF_D - 0.05, TRAY_THICK, (0.0, 0.0, tray_z), parts)
    add_box("Paper_{:02d}".format(i), SHELF_W - 0.15, SHELF_D - 0.15, 0.005,
            (0.0, 0.0, tray_z + TRAY_THICK / 2.0 + 0.0025), paper_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in paper_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = paper_parts[0]
bpy.ops.object.join()
paper_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
paper_obj.select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_HerbariumShelf_Ciencias_A"
mesh_obj.data.name = "SM_HerbariumShelf_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_HerbariumShelf")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.42, 0.30, 0.19, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.65

mat_paper = bpy.data.materials.new(name="M_Paper_HerbariumSpecimen")
mat_paper.use_nodes = True
bsdf_p = mat_paper.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.85, 0.80, 0.65, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_paper)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    is_paper = False
    for tray_z in tray_zs:
        if abs(cz - (tray_z + TRAY_THICK / 2.0 + 0.0025)) < 0.004:
            is_paper = True
            break
    if is_paper:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, SHELF_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_HerbariumShelf_Ciencias_A_00"
collision_obj.scale = (SHELF_W, SHELF_D, SHELF_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_HerbariumShelf_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
