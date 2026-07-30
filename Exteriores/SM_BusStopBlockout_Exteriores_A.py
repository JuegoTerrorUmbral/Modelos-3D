import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Parada principal de autobus (ARC-EXT-003), escenario del Capitulo 7
# (Autobus). (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt,
# seccion de vehiculos: "Parada principal: plataforma de 25 x 5 m;
# refugio de 12 x 3 m".)
# Plataforma elevada + refugio (techo + pared trasera + 2 paredes
# laterales de vidrio, SIN pared frontal a proposito, para abordar el
# autobus). Origen en el piso, centrado en la plataforma.

PLATFORM_W = 25.0
PLATFORM_D = 5.0
PLATFORM_H = 0.15

SHELTER_W = 12.0
SHELTER_D = 3.0
SHELTER_WALL_H = 2.20
ROOF_THICK = 0.10
WALL_THICK = 0.05

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Platform", PLATFORM_W, PLATFORM_D, PLATFORM_H, (0.0, 0.0, PLATFORM_H / 2.0), parts)

shelter_back_y = PLATFORM_D / 2.0 - SHELTER_D + WALL_THICK / 2.0
add_box("Shelter_Back", SHELTER_W, WALL_THICK, SHELTER_WALL_H,
        (0.0, shelter_back_y, PLATFORM_H + SHELTER_WALL_H / 2.0), parts)

half_sw = SHELTER_W / 2.0 - WALL_THICK / 2.0
shelter_side_center_y = shelter_back_y + SHELTER_D / 2.0
for sx in (-1, 1):
    add_box("Shelter_Side_{}".format(sx), WALL_THICK, SHELTER_D, SHELTER_WALL_H,
            (sx * half_sw, shelter_side_center_y, PLATFORM_H + SHELTER_WALL_H / 2.0), parts)

add_box("Roof", SHELTER_W, SHELTER_D, ROOF_THICK,
        (0.0, shelter_side_center_y, PLATFORM_H + SHELTER_WALL_H + ROOF_THICK / 2.0), parts)

BENCH_W, BENCH_D, BENCH_H = SHELTER_W * 0.6, 0.40, 0.45
add_box("Bench", BENCH_W, BENCH_D, BENCH_H,
        (0.0, shelter_back_y + WALL_THICK / 2.0 + BENCH_D / 2.0, PLATFORM_H + BENCH_H / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_BusStopBlockout_Exteriores_A"
mesh_obj.data.name = "SM_BusStopBlockout_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_concrete = bpy.data.materials.new(name="M_Concrete_BusStopPlatform")
mat_concrete.use_nodes = True
bsdf_cn = mat_concrete.node_tree.nodes.get("Principled BSDF")
if bsdf_cn:
    bsdf_cn.inputs["Base Color"].default_value = (0.55, 0.53, 0.50, 1.0)
    bsdf_cn.inputs["Roughness"].default_value = 0.75

mat_metal = bpy.data.materials.new(name="M_Metal_BusStopFrame")
mat_metal.use_nodes = True
bsdf_mt = mat_metal.node_tree.nodes.get("Principled BSDF")
if bsdf_mt:
    bsdf_mt.inputs["Base Color"].default_value = (0.35, 0.36, 0.38, 1.0)
    bsdf_mt.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_mt.inputs:
        bsdf_mt.inputs["Metallic"].default_value = 0.5

mat_glass = bpy.data.materials.new(name="M_Glass_BusStopWall")
mat_glass.use_nodes = True
bsdf_gl = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_gl:
    bsdf_gl.inputs["Base Color"].default_value = (0.75, 0.85, 0.85, 1.0)
    bsdf_gl.inputs["Roughness"].default_value = 0.1

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_concrete)
mesh_obj.data.materials.append(mat_metal)
mesh_obj.data.materials.append(mat_glass)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cz <= PLATFORM_H + 0.001:
        continue
    is_side_wall = abs(cx) > half_sw - 0.1 and cz < PLATFORM_H + SHELTER_WALL_H + 0.01
    if is_side_wall:
        poly.material_index = 2
    else:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, PLATFORM_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_BusStopBlockout_Exteriores_A_00"
collision_obj.scale = (PLATFORM_W, PLATFORM_D, PLATFORM_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_BusStopBlockout_Exteriores_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
