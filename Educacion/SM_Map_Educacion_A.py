import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mapa hacia Mantenimiento e Ingenieria (PRP-EDU-001), la pista del
# final del Capitulo 3 (Proyecto_Memoria_Definitivo_3_Dias_Terror_
# Intenso.txt: "Pista: Mapa hacia Mantenimiento e Ingenieria").
# Panel de mapa enmarcado, tipo cartel de evacuacion/directorio (mismo
# criterio de PRP-LIB-001, cartel/directorio de la Biblioteca). El
# contenido real del mapa (dibujo/texto) es arte final via textura, no
# geometria; la superficie usa un material placeholder.
# Pivote en el piso, centrado en el ancho, contra la pared (Y=0 = cara
# trasera del marco).

MAP_W = 0.90
MAP_H = 0.70
BOTTOM_Z = 1.10

FRAME_MARGIN = 0.03
FRAME_DEPTH = 0.025
MAP_DEPTH = 0.008

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


frame_w = MAP_W + FRAME_MARGIN * 2.0
frame_h = MAP_H + FRAME_MARGIN * 2.0
center_z = BOTTOM_Z + frame_h / 2.0

add_box("Frame", frame_w, FRAME_DEPTH, frame_h, (0.0, FRAME_DEPTH / 2.0, center_z), parts)
add_box("MapSurface", MAP_W, MAP_DEPTH, MAP_H,
        (0.0, FRAME_DEPTH + MAP_DEPTH / 2.0, BOTTOM_Z + MAP_H / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Map_Educacion_A"
mesh_obj.data.name = "SM_Map_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Metal_MapFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.15, 0.15, 0.16, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.5

mat_map = bpy.data.materials.new(name="M_PLACEHOLDER_Map")
mat_map.use_nodes = True
bsdf_mp = mat_map.node_tree.nodes.get("Principled BSDF")
if bsdf_mp:
    bsdf_mp.inputs["Base Color"].default_value = (0.85, 0.20, 0.75, 1.0)
    bsdf_mp.inputs["Roughness"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_map)

mesh = mesh_obj.data
map_min_y = FRAME_DEPTH + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy > map_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, FRAME_DEPTH / 2.0, center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Map_Educacion_A_00"
collision_obj.scale = (frame_w, FRAME_DEPTH, frame_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_Map_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
