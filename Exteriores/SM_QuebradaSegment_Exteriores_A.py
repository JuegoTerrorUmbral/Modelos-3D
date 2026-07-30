import math

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Segmento modular de Quebrada (guion seccion 11, QUEBRADA):
# "Ancho: 5 a 8 m", "Profundidad: 1 a 2,5 m", "Longitud: 600 a 900 m"
# (NO se modela la longitud completa: es un tramo repetible de 30 m).
# Ancho promedio pedido (6.5 m) tomado como ancho SUPERIOR (nivel de
# terreno, boca del cauce); el fondo es mas angosto (3.5 m) y las
# paredes bajan en talud (inclinadas, no verticales) hasta el fondo,
# con una superficie de agua plana cerca del fondo.
#
# Las paredes en talud se aproximan con cajas delgadas rotadas (blockout,
# no geometria de terreno definitiva). Convencion de ejes: X = ancho,
# Y = largo (direccion del cauce), Z = 0 es el nivel de terreno.

TOP_WIDTH = 6.5
BOTTOM_WIDTH = 3.5
DEPTH = 1.8
LENGTH = 30.0
WALL_THICK = 0.15
FLOOR_THICK = 0.15
WATER_DEPTH = 0.3  # profundidad de la lamina de agua sobre el fondo del cauce
WATER_MARGIN = 0.2  # margen respecto a las paredes para que el agua no las atraviese

half_top = TOP_WIDTH / 2.0
half_bottom = BOTTOM_WIDTH / 2.0
slope_run = half_top - half_bottom
theta = math.atan2(slope_run, DEPTH)
wall_len = math.sqrt(slope_run * slope_run + DEPTH * DEPTH)
wall_center_x = (half_top + half_bottom) / 2.0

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


# Fondo del cauce: su cara superior queda a Z = -DEPTH, coincidiendo con
# el borde inferior de ambas paredes en talud.
add_box("Floor", BOTTOM_WIDTH, LENGTH, FLOOR_THICK, (0.0, 0.0, -DEPTH - FLOOR_THICK / 2.0), parts)

# Pared izquierda: arriba en (-half_top, 0) a nivel de terreno, abajo en
# (-half_bottom, -DEPTH). Rotacion en Y = -theta (verificado
# analiticamente con la matriz de rotacion estandar de Blender).
add_box(
    "WallLeft", WALL_THICK, LENGTH, wall_len,
    (-wall_center_x, 0.0, -DEPTH / 2.0), parts, rot=(0.0, -theta, 0.0),
)

# Pared derecha: espejo de la izquierda, rotacion en Y = +theta.
add_box(
    "WallRight", WALL_THICK, LENGTH, wall_len,
    (wall_center_x, 0.0, -DEPTH / 2.0), parts, rot=(0.0, theta, 0.0),
)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_QuebradaSegment_Exteriores_A"
mesh_obj.data.name = "SM_QuebradaSegment_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_dirt = bpy.data.materials.new(name="M_PLACEHOLDER_Quebrada")
mat_dirt.use_nodes = True
bsdf_d = mat_dirt.node_tree.nodes.get("Principled BSDF")
if bsdf_d:
    bsdf_d.inputs["Base Color"].default_value = (0.28, 0.22, 0.15, 1.0)
    bsdf_d.inputs["Roughness"].default_value = 0.95
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_dirt)

mat_water = bpy.data.materials.new(name="M_Water_QuebradaSurface")
mat_water.use_nodes = True
bsdf_w = mat_water.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.15, 0.4, 0.45, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.05
    if "Transmission Weight" in bsdf_w.inputs:
        bsdf_w.inputs["Transmission Weight"].default_value = 0.7

# Lamina de agua: objeto propio con su propio material, unido DESPUES de
# asignar el material base al cauce (mismo criterio seguro que en los
# demas segmentos: material por objeto antes del join final).
water_width = BOTTOM_WIDTH - WATER_MARGIN * 2.0
water_top_z = -DEPTH + WATER_DEPTH
water_parts = []
water = add_box("WaterSurface", water_width, LENGTH, 0.05, (0.0, 0.0, water_top_z - 0.025), water_parts)
water.data.materials.append(mat_water)

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
water.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.join()

final_obj = bpy.context.active_object
final_obj.name = "SM_QuebradaSegment_Exteriores_A"
final_obj.data.name = "SM_QuebradaSegment_Exteriores_A_Mesh"

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -DEPTH / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_QuebradaSegment_Exteriores_A_00"
collision_obj.scale = (TOP_WIDTH, LENGTH, DEPTH)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_QuebradaSegment_Exteriores_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_QuebradaSegment_Exteriores_A.fbx"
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
