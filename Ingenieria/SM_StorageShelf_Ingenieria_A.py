import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Estanteria metalica de la sala de materiales de Ingenieria
# (FUR-ING-003). Mismo diseno que SM_StorageShelf_Mantenimiento_A.py,
# renombrada para la zona ING. Modulo repetible para la sala de
# 15x18 m.
# CORREGIDO (revision de usuario): se agrego una tapa superior a nivel
# de los postes (antes quedaba abierta por arriba, con el ultimo
# estante mas abajo que la punta de los postes).

SHELF_W = 1.20
SHELF_D = 0.45
SHELF_H = 2.00
N_SHELVES = 5
FRAME_SIZE = 0.04
BOARD_THICK = 0.02

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


half_w = SHELF_W / 2.0 - FRAME_SIZE / 2.0
half_d = SHELF_D / 2.0 - FRAME_SIZE / 2.0
for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    add_box("Post_{}_{}".format(sx, sy), FRAME_SIZE, FRAME_SIZE, SHELF_H,
            (sx * half_w, sy * half_d, SHELF_H / 2.0))
for i in range(N_SHELVES):
    z = (i + 1) * SHELF_H / (N_SHELVES + 1)
    add_box("Shelf_{}".format(i), SHELF_W, SHELF_D, BOARD_THICK, (0.0, 0.0, z))
add_box("TopLid", SHELF_W, SHELF_D, BOARD_THICK, (0.0, 0.0, SHELF_H - BOARD_THICK / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_StorageShelf_Ingenieria_A"
mesh_obj.data.name = "SM_StorageShelf_Ingenieria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new(name="M_Metal_StorageShelfIng")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.45, 0.45, 0.46, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.4
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, SHELF_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_StorageShelf_Ingenieria_A_00"
collision_obj.scale = (SHELF_W, SHELF_D, SHELF_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_StorageShelf_Ingenieria_A.blend")

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ingenieria\\SM_StorageShelf_Ingenieria_A.fbx",
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
