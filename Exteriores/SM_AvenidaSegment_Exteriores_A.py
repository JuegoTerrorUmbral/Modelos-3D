import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Segmento modular de Avenida (guion seccion 11, CALLES: "Avenida: 7 a 8 m").
# Ancho medio del rango (7.5 m) x 20 m de largo, pieza repetible para
# encadenar tramos en Unreal (se acomoda el layout final alla). Linea
# central discontinua (pintura) como detalle de material sobre el asfalto.
# Convencion de ejes: X = ancho de la via, Y = largo (direccion de avance).

WIDTH = 7.5
LENGTH = 20.0
FLOOR_THICK = 0.15
LINE_W = 0.15
LINE_LEN = 3.0
LINE_THICK = 0.03
DASH_CENTERS = [-7.5, -2.5, 2.5, 7.5]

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


add_box("Floor", WIDTH, LENGTH, FLOOR_THICK, (0.0, 0.0, FLOOR_THICK / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_AvenidaSegment_Exteriores_A"
mesh_obj.data.name = "SM_AvenidaSegment_Exteriores_A_Mesh"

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
    bsdf_a.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf_a.inputs["Roughness"].default_value = 0.85
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_asphalt)

mat_paint = bpy.data.materials.new(name="M_Paint_AvenidaLine")
mat_paint.use_nodes = True
bsdf_p = mat_paint.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.85, 0.7, 0.1, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.5

# Lineas de pintura discontinuas: cada tramo es un OBJETO propio con su
# propio material asignado ANTES del join final. Asi Blender preserva la
# asignacion de material por cara usando el join (evita depender de un
# umbral de posicion que podria "tragarse" el piso grande completo).
dash_parts = []
line_z = FLOOR_THICK + LINE_THICK / 2.0
for i, y in enumerate(DASH_CENTERS):
    dash = add_box("LineDash_{}".format(i), LINE_W, LINE_LEN, LINE_THICK, (0.0, y, line_z), dash_parts)
    dash.data.materials.append(mat_paint)

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
for d in dash_parts:
    d.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.join()

final_obj = bpy.context.active_object
final_obj.name = "SM_AvenidaSegment_Exteriores_A"
final_obj.data.name = "SM_AvenidaSegment_Exteriores_A_Mesh"

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_AvenidaSegment_Exteriores_A_00"
collision_obj.scale = (WIDTH, LENGTH, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_AvenidaSegment_Exteriores_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_AvenidaSegment_Exteriores_A.fbx"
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
