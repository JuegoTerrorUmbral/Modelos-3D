import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Fila de asientos del interior del autobus (Capitulo 7: "pasajeros
# progresivos", "pasajero del ultimo asiento", persecucion por el
# pasillo). Banca para 2 personas, cojin y respaldo continuos, SIN
# nada en el medio (CORREGIDO: el usuario rechazo la version con un
# divisor/apoyabrazos central -- "los bancos no deben de tener nada en
# el medio, debe de ser un solo sillon"). Modulo repetible a lo largo
# del pasillo del autobus (SM_Bus_Exteriores_A). Pivote en el piso,
# centrado en el frente del asiento.

SEAT_W = 0.90
SEAT_D = 0.50
SEAT_H = 0.45
SEAT_THICK = 0.10
BACK_H = 0.55
BACK_THICK = 0.08

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


seat_top_z = SEAT_H
add_box("SeatCushion", SEAT_W, SEAT_D, SEAT_THICK, (0.0, 0.0, seat_top_z - SEAT_THICK / 2.0), parts)

for lx in (-SEAT_W / 2.0 + 0.03, SEAT_W / 2.0 - 0.03):
    add_box("Leg_{}".format(lx), 0.04, 0.04, seat_top_z - SEAT_THICK, (lx, 0.0, (seat_top_z - SEAT_THICK) / 2.0), parts)

back_z = seat_top_z + BACK_H / 2.0
add_box("Backrest", SEAT_W, BACK_THICK, BACK_H, (0.0, -SEAT_D / 2.0 + BACK_THICK / 2.0, back_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_BusSeatRow_Exteriores_A"
mesh_obj.data.name = "SM_BusSeatRow_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_BusSeatFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.25, 0.25, 0.27, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5
    bsdf_fr.inputs["Metallic"].default_value = 0.6

mat_cushion = bpy.data.materials.new(name="M_Fabric_BusSeatCushion")
mat_cushion.use_nodes = True
bsdf_c = mat_cushion.node_tree.nodes.get("Principled BSDF")
if bsdf_c:
    bsdf_c.inputs["Base Color"].default_value = (0.45, 0.15, 0.15, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_cushion)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if cz > seat_top_z - SEAT_THICK - 0.001 and cy > -SEAT_D / 2.0 + BACK_THICK:
        poly.material_index = 1
    elif cy < -SEAT_D / 2.0 + BACK_THICK and cz > seat_top_z - 0.001:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (seat_top_z + BACK_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_BusSeatRow_Exteriores_A_00"
collision_obj.scale = (SEAT_W, SEAT_D, seat_top_z + BACK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_BusSeatRow_Exteriores_A.blend")

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_BusSeatRow_Exteriores_A.fbx",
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
