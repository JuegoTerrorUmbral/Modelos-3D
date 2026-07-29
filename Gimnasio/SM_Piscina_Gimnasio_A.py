import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Piscina del Gimnasio (ARC-GYM-004): 25 x 12.5 m.
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion
# 10.15: "Piscina: 25 x 12.5 m".) Basin hundido DENTRO de la nave de
# la piscina cubierta (ARC-GYM-002), no un cuarto con puerta propia.
# Escenario de "Piscina muestra a Sharon" (Capitulo 14). Profundidad
# tipica de piscina: 1.80 m. Pivote en el piso (nivel del borde de la
# piscina, Z=0), la piscina se hunde hacia abajo desde ahi.

POOL_W = 25.0
POOL_D = 12.5
POOL_DEPTH = 1.80
WALL_THICK = 0.20
FLOOR_THICK = 0.15
WATER_TOP_Z = -0.30

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


half_w = POOL_W / 2.0
half_d = POOL_D / 2.0
bottom_z = -POOL_DEPTH

add_box("Floor", POOL_W, POOL_D, FLOOR_THICK, (0.0, 0.0, bottom_z - FLOOR_THICK / 2.0), parts)

wall_h = POOL_DEPTH
wall_center_z = bottom_z + wall_h / 2.0
add_box("Wall_Front", POOL_W, WALL_THICK, wall_h, (0.0, -half_d + WALL_THICK / 2.0, wall_center_z), parts)
add_box("Wall_Back", POOL_W, WALL_THICK, wall_h, (0.0, half_d - WALL_THICK / 2.0, wall_center_z), parts)
add_box("Wall_Left", WALL_THICK, POOL_D, wall_h, (-half_w + WALL_THICK / 2.0, 0.0, wall_center_z), parts)
add_box("Wall_Right", WALL_THICK, POOL_D, wall_h, (half_w - WALL_THICK / 2.0, 0.0, wall_center_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Piscina_Gimnasio_A"
mesh_obj.data.name = "SM_Piscina_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_tile = bpy.data.materials.new(name="M_Tile_PiscinaBasin")
mat_tile.use_nodes = True
bsdf_t = mat_tile.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.75, 0.85, 0.88, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.3
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_tile)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, WATER_TOP_Z - 0.025))
water_obj = bpy.context.active_object
water_obj.name = "WaterSurface"
water_obj.scale = (POOL_W - WALL_THICK * 2.0, POOL_D - WALL_THICK * 2.0, 0.05)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

mat_water = bpy.data.materials.new(name="M_Water_PiscinaSurface")
mat_water.use_nodes = True
bsdf_w = mat_water.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.15, 0.45, 0.55, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.05
    if "Transmission Weight" in bsdf_w.inputs:
        bsdf_w.inputs["Transmission Weight"].default_value = 0.7
water_obj.data.materials.clear()
water_obj.data.materials.append(mat_water)

bpy.ops.object.select_all(action='DESELECT')
mesh_obj.select_set(True)
water_obj.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
bpy.ops.object.join()

final_obj = bpy.context.active_object
final_obj.name = "SM_Piscina_Gimnasio_A"
final_obj.data.name = "SM_Piscina_Gimnasio_A_Mesh"

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, bottom_z + POOL_DEPTH / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Piscina_Gimnasio_A_00"
collision_obj.scale = (POOL_W, POOL_D, POOL_DEPTH)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_Piscina_Gimnasio_A.blend")

print("RESULT_NAME:", final_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*final_obj.dimensions))
