import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Parqueo pequeno (guion seccion 11, PARQUEOS: "Pequeno: 25 x 30 m").
# Piso + lineas de espacios de estacionamiento, mismo criterio que
# SM_CanchaFloor_Gimnasio_A: piso base + segundo material para las
# lineas. Dos filas de plazas (una a cada extremo) mirando hacia un
# pasillo central de circulacion. Convencion de ejes: X = ancho (25 m),
# Y = largo (30 m).

PARK_W = 25.0
PARK_L = 30.0
FLOOR_THICK = 0.12
STALL_WIDTH = 2.5
STALL_DEPTH = 5.0
LINE_W = 0.10
LINE_THICK = 0.03

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


add_box("Floor", PARK_W, PARK_L, FLOOR_THICK, (0.0, 0.0, FLOOR_THICK / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_ParkingLotSmall_Exteriores_A"
mesh_obj.data.name = "SM_ParkingLotSmall_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_asphalt = bpy.data.materials.new(name="M_PLACEHOLDER_Asfalto")
mat_asphalt.use_nodes = True
bsdf_a = mat_asphalt.node_tree.nodes.get("Principled BSDF")
if bsdf_a:
    bsdf_a.inputs["Base Color"].default_value = (0.1, 0.1, 0.11, 1.0)
    bsdf_a.inputs["Roughness"].default_value = 0.85
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_asphalt)

mat_line = bpy.data.materials.new(name="M_Paint_ParkingLine")
mat_line.use_nodes = True
bsdf_l = mat_line.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.9, 0.9, 0.85, 1.0)
    bsdf_l.inputs["Roughness"].default_value = 0.5

# Lineas divisorias de plazas: objetos propios con su propio material,
# unidos DESPUES de asignar el material base al piso (mismo criterio
# seguro que en los demas segmentos de Exteriores).
n_stalls = int(PARK_W / STALL_WIDTH)
row_y_top = PARK_L / 2.0 - STALL_DEPTH / 2.0
row_y_bottom = -PARK_L / 2.0 + STALL_DEPTH / 2.0
line_z = FLOOR_THICK + LINE_THICK / 2.0

line_parts = []
for i in range(n_stalls + 1):
    x = -PARK_W / 2.0 + i * STALL_WIDTH
    l1 = add_box("Divider_Top_{}".format(i), LINE_W, STALL_DEPTH, LINE_THICK, (x, row_y_top, line_z), line_parts)
    l1.data.materials.append(mat_line)
    l2 = add_box("Divider_Bottom_{}".format(i), LINE_W, STALL_DEPTH, LINE_THICK, (x, row_y_bottom, line_z), line_parts)
    l2.data.materials.append(mat_line)

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
for l in line_parts:
    l.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.join()

final_obj = bpy.context.active_object
final_obj.name = "SM_ParkingLotSmall_Exteriores_A"
final_obj.data.name = "SM_ParkingLotSmall_Exteriores_A_Mesh"

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ParkingLotSmall_Exteriores_A_00"
collision_obj.scale = (PARK_W, PARK_L, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_ParkingLotSmall_Exteriores_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_ParkingLotSmall_Exteriores_A.fbx"
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", final_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*final_obj.dimensions))
