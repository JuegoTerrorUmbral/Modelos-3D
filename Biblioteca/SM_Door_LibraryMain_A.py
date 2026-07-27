import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Puerta principal doble de la Biblioteca (ARC-LIB-001).
# Version 3, pedida en revisarEdificios.txt: los panos fijos deben
# medir lo mismo (alto y ancho) que las hojas que se mueven, no ser
# mas angostos. Como el alto ya era el mismo (FRAME_H, sin cabezal),
# el cambio real es PANEL_W = LEAF_W. Eso obliga a ensanchar el hueco:
# el ancho total (FRAME_W) ya no es fijo en 2.20 m, se calcula solo a
# partir de PANEL_W/MULLION_W/LEAF_W (ver SM_VestibuloBlockout_Library_A.py,
# MAIN_DOOR_W debe coincidir con este valor).
#
# Layout en X (simetrico respecto a X=0), de afuera hacia el centro:
# Panel fijo | Junquillo | Hoja | Junquillo central | Hoja | Junquillo
# | Panel fijo. Las 2 hojas centrales suman 1.80 m de ancho util
# (limite inferior de "PUERTA DOBLE" en
# Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion 3).
#
# Piezas moviles separadas (seccion 10 de la guia: "Todo objeto que se
# movera debe modelarse como pieza separada"): el marco+panos fijos NO
# se unen a las hojas. Cada hoja tiene su propio pivote en el canto
# exterior (junto al pano fijo de su lado), a nivel de piso, para que
# al rotar en Unreal abra "hacia los lados" (se pliega contra el pano
# fijo vecino), tal como pide la nota de revision.

FRAME_H = 2.60
FRAME_DEPTH = 0.10

PANEL_W = 0.90
MULLION_W = 0.04
LEAF_W = 0.90
LEAF_THICK = 0.05

HANDLE_W = 0.03
HANDLE_D = 0.03
HANDLE_H = 0.15
HANDLE_Z = 1.00


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def finalize_mesh(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')


# limites acumulados en X, de centro hacia afuera (simetrico respecto
# a X=0): b1 = borde del junquillo central, b2 = borde exterior de la
# hoja (= pivote de bisagra), b3 = borde exterior del junquillo
# lateral, b4 = borde exterior del pano fijo (= FRAME_W / 2).
b1 = MULLION_W / 2.0
b2 = b1 + LEAF_W
b3 = b2 + MULLION_W
b4 = b3 + PANEL_W
FRAME_W = b4 * 2.0

# --- marco fijo: 2 panos + 3 junquillos ---
frame_parts = []
mat_z = FRAME_H / 2.0

# junquillo central (entre las 2 hojas)
add_box("Mullion_C", MULLION_W, FRAME_DEPTH, FRAME_H, (0.0, 0.0, mat_z), frame_parts)

for side in (-1.0, 1.0):
    mullion_x = side * (b2 + b3) / 2.0
    panel_x = side * (b3 + b4) / 2.0
    add_box("Mullion_{}".format("L" if side < 0 else "R"),
            MULLION_W, FRAME_DEPTH, FRAME_H, (mullion_x, 0.0, mat_z), frame_parts)
    add_box("Panel_{}".format("L" if side < 0 else "R"),
            PANEL_W, FRAME_DEPTH * 0.5, FRAME_H, (panel_x, 0.0, mat_z), frame_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in frame_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = frame_parts[0]
bpy.ops.object.join()

frame_obj = bpy.context.active_object
frame_obj.name = "SM_DoorFrame_LibraryMain_A"
frame_obj.data.name = "SM_DoorFrame_LibraryMain_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

finalize_mesh(frame_obj)

mat_frame = bpy.data.materials.new(name="M_Wood_Dark_DoorFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.18, 0.12, 0.08, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.55

mat_glass = bpy.data.materials.new(name="M_Glass_DoorPanel")
mat_glass.use_nodes = True
bsdf_gl = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_gl:
    bsdf_gl.inputs["Base Color"].default_value = (0.75, 0.85, 0.85, 1.0)
    bsdf_gl.inputs["Roughness"].default_value = 0.1
    if "Transmission Weight" in bsdf_gl.inputs:
        bsdf_gl.inputs["Transmission Weight"].default_value = 0.9

frame_obj.data.materials.clear()
frame_obj.data.materials.append(mat_frame)
frame_obj.data.materials.append(mat_glass)

panel_min_x = b3 + 0.001
for poly in frame_obj.data.polygons:
    coords = [frame_obj.data.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    if abs(cx) > panel_min_x:
        poly.material_index = 1

for side, tag in ((-1.0, "00"), (1.0, "01")):
    flank_x = side * (b2 + b4) / 2.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(flank_x, 0.0, mat_z))
    ucx = bpy.context.active_object
    ucx.name = "UCX_SM_DoorFrame_LibraryMain_A_{}".format(tag)
    ucx.scale = (b4 - b2, FRAME_DEPTH, FRAME_H)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ucx.display_type = 'WIRE'
    ucx.hide_render = True

mat_leaf = bpy.data.materials.new(name="M_Wood_Dark_DoorLeaf")
mat_leaf.use_nodes = True
bsdf_lf = mat_leaf.node_tree.nodes.get("Principled BSDF")
if bsdf_lf:
    bsdf_lf.inputs["Base Color"].default_value = (0.22, 0.14, 0.09, 1.0)
    bsdf_lf.inputs["Roughness"].default_value = 0.5

mat_handle = bpy.data.materials.new(name="M_Metal_DoorHandle")
mat_handle.use_nodes = True
bsdf_hd = mat_handle.node_tree.nodes.get("Principled BSDF")
if bsdf_hd:
    bsdf_hd.inputs["Base Color"].default_value = (0.65, 0.65, 0.68, 1.0)
    bsdf_hd.inputs["Roughness"].default_value = 0.3
    if "Metallic" in bsdf_hd.inputs:
        bsdf_hd.inputs["Metallic"].default_value = 1.0

# --- 2 hojas, pivote en el canto exterior (junto al pano fijo de su lado) ---
for side, tag in ((-1.0, "L"), (1.0, "R")):
    leaf_center_x = side * (LEAF_W / 2.0 + MULLION_W / 2.0)
    hinge_x = side * (LEAF_W + MULLION_W / 2.0)
    handle_x = side * (0.10)
    handle_y = LEAF_THICK / 2.0 + HANDLE_D / 2.0

    leaf_parts = []
    add_box("LeafSlab_{}".format(tag), LEAF_W, LEAF_THICK, FRAME_H,
            (leaf_center_x, 0.0, FRAME_H / 2.0), leaf_parts)
    add_box("Handle_{}".format(tag), HANDLE_W, HANDLE_D, HANDLE_H,
            (handle_x, handle_y, HANDLE_Z), leaf_parts)

    bpy.ops.object.select_all(action='DESELECT')
    for p in leaf_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = leaf_parts[0]
    bpy.ops.object.join()

    leaf_obj = bpy.context.active_object
    leaf_obj.name = "SM_DoorLeaf_LibraryMain_A_{}".format(tag)
    leaf_obj.data.name = "SM_DoorLeaf_LibraryMain_A_{}_Mesh".format(tag)

    # pivote en el canto de la bisagra (borde exterior de la hoja), a
    # nivel de piso, para que la rotacion en Unreal abra "hacia el
    # lado" del pano fijo vecino
    bpy.context.scene.cursor.location = (hinge_x, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    finalize_mesh(leaf_obj)

    leaf_obj.data.materials.clear()
    leaf_obj.data.materials.append(mat_leaf)
    leaf_obj.data.materials.append(mat_handle)

    handle_min_y = LEAF_THICK / 2.0 + 0.001
    for poly in leaf_obj.data.polygons:
        coords = [leaf_obj.data.vertices[v].co for v in poly.vertices]
        cy = sum(c.y for c in coords) / len(coords)
        if cy > handle_min_y:
            poly.material_index = 1

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(leaf_center_x, 0.0, FRAME_H / 2.0))
    ucx_leaf = bpy.context.active_object
    ucx_leaf.name = "UCX_SM_DoorLeaf_LibraryMain_A_{}_00".format(tag)
    ucx_leaf.scale = (LEAF_W, LEAF_THICK, FRAME_H)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ucx_leaf.display_type = 'WIRE'
    ucx_leaf.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_Door_LibraryMain_A.blend")

for name in ("SM_DoorFrame_LibraryMain_A", "SM_DoorLeaf_LibraryMain_A_L", "SM_DoorLeaf_LibraryMain_A_R"):
    o = bpy.data.objects[name]
    print("RESULT_NAME:", o.name)
    print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*o.dimensions))
