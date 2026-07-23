import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Fachada principal de Estudios Generales (ARC-GEN-001).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion 10.2:
# "Arbol: 20 a 22 m de ancho y 12 a 15 m de alto". Se eligio 21 x 13.5 m.
# Puerta principal doble de 2.20 m, igual que la del vestibulo
# ARC-GEN-002 (SM_VestibuloBlockout_Generales_A, DOOR_W=2.20).)
#
# El Arbol del Conocimiento tallado en la fachada NO se genera aqui por
# primitivas: es un elemento escultorico/organico, y el proyecto ya
# probo (y descarto) generar formas organicas asi con la fuente central
# ARC-EXT-002 (5 conceptos rechazados) y con los arboles de la plaza
# ENV-EXT-001 (2 intentos rechazados, "parecia poste de luz"). Para no
# repetir ese problema, este blockout deja solo un panel plano hundido
# (marcador de area, sin talla) donde ira el relieve en la pasada de
# arte final. Estado: [P] Provisional, igual que ARC-EXT-002.

FACADE_W = 21.0
FACADE_H = 13.5
FACADE_THICK = 0.35

DOOR_W = 2.20
DOOR_H = 2.60

PANEL_W = 10.0
PANEL_H = 8.0
PANEL_BOTTOM_Z = 4.2
PANEL_RECESS = 0.06

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


half_w = FACADE_W / 2.0

# muro de fachada partido en 2 columnas laterales + dintel sobre la puerta,
# dejando el hueco de la puerta principal en el centro
side_w = (FACADE_W - DOOR_W) / 2.0
add_box("Facade_L", side_w, FACADE_THICK, FACADE_H,
        (-half_w + side_w / 2.0, 0.0, FACADE_H / 2.0))
add_box("Facade_R", side_w, FACADE_THICK, FACADE_H,
        (half_w - side_w / 2.0, 0.0, FACADE_H / 2.0))
add_box("Facade_Header", DOOR_W, FACADE_THICK, FACADE_H - DOOR_H,
        (0.0, 0.0, DOOR_H + (FACADE_H - DOOR_H) / 2.0))

# panel marcador para el futuro relieve del Arbol del Conocimiento
# (ligeramente hundido respecto a la cara frontal de la fachada)
add_box("TreePanel_Placeholder", PANEL_W, FACADE_THICK - PANEL_RECESS, PANEL_H,
        (0.0, PANEL_RECESS / 2.0, PANEL_BOTTOM_Z + PANEL_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Facade_Generales_A"
mesh_obj.data.name = "SM_Facade_Generales_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wall = bpy.data.materials.new(name="M_Concrete_FacadeGenerales")
mat_wall.use_nodes = True
bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.62, 0.58, 0.52, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.75

mat_panel = bpy.data.materials.new(name="M_PLACEHOLDER_TreeRelief")
mat_panel.use_nodes = True
bsdf_p = mat_panel.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.85, 0.20, 0.75, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wall)
mesh_obj.data.materials.append(mat_panel)

mesh = mesh_obj.data
panel_min_y = PANEL_RECESS / 2.0 - 0.01
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if (abs(cx) < PANEL_W / 2.0 and cy > panel_min_y
            and PANEL_BOTTOM_Z < cz < PANEL_BOTTOM_Z + PANEL_H):
        poly.material_index = 1

# colision simple: 2 cajas para las columnas laterales de la fachada
# (no se bloquea el hueco de la puerta)
bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(-half_w + side_w / 2.0, 0.0, FACADE_H / 2.0))
col_l = bpy.context.active_object
col_l.name = "UCX_SM_Facade_Generales_A_00"
col_l.scale = (side_w, FACADE_THICK, FACADE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_l.display_type = 'WIRE'
col_l.hide_render = True

bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(half_w - side_w / 2.0, 0.0, FACADE_H / 2.0))
col_r = bpy.context.active_object
col_r.name = "UCX_SM_Facade_Generales_A_01"
col_r.scale = (side_w, FACADE_THICK, FACADE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
col_r.display_type = 'WIRE'
col_r.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_Facade_Generales_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
