import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Espejo con mensajes de Estudios Generales (PRP-GEN-005).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 2,
# seccion "Generales": "Espejo con mensajes".) Aqui solo se modela el
# espejo (marco + superficie reflectante); el efecto de que aparezcan
# mensajes en el vidrio es material/VFX que se arma en Unreal
# (Render Target o Post Process), no geometria, mismo criterio que el
# fluido oscuro (VFX-LIB-001).
# Espejo de pared tipico: 0.60 x 1.20 m, borde inferior a 0.90 m
# (mismo criterio de altura que SM_Blackboard_Aula_A). Marco delgado
# tipo espejo de pasillo, superficie reflectante protruyendo del
# marco (no hundida, mismo criterio ya corregido en
# SM_Facade_Generales_A y SM_Blackboard_Aula_A para evitar solape).
# Pivote en el piso, centrado en el ancho, contra la pared (Y=0 = cara
# trasera del marco).

MIRROR_W = 0.60
MIRROR_H = 1.20
BOTTOM_Z = 0.90

FRAME_MARGIN = 0.04
FRAME_DEPTH = 0.03
GLASS_DEPTH = 0.01

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


frame_w = MIRROR_W + FRAME_MARGIN * 2.0
frame_h = MIRROR_H + FRAME_MARGIN * 2.0
center_z = BOTTOM_Z + frame_h / 2.0

add_box("Frame", frame_w, FRAME_DEPTH, frame_h, (0.0, FRAME_DEPTH / 2.0, center_z), parts)
add_box("Glass", MIRROR_W, GLASS_DEPTH, MIRROR_H,
        (0.0, FRAME_DEPTH + GLASS_DEPTH / 2.0, BOTTOM_Z + MIRROR_H / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Mirror_Generales_A"
mesh_obj.data.name = "SM_Mirror_Generales_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Wood_MirrorFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.20, 0.13, 0.08, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.55

mat_glass = bpy.data.materials.new(name="M_Mirror_Glass")
mat_glass.use_nodes = True
bsdf_gl = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_gl:
    bsdf_gl.inputs["Base Color"].default_value = (0.9, 0.9, 0.92, 1.0)
    bsdf_gl.inputs["Roughness"].default_value = 0.03
    if "Metallic" in bsdf_gl.inputs:
        bsdf_gl.inputs["Metallic"].default_value = 1.0

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_glass)

mesh = mesh_obj.data
glass_min_y = FRAME_DEPTH + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy > glass_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, FRAME_DEPTH / 2.0, center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Mirror_Generales_A_00"
collision_obj.scale = (frame_w, FRAME_DEPTH, frame_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_Mirror_Generales_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
