import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Altavoz con pedidos de la Soda de Estudios Generales (PRP-GEN-004).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 2,
# seccion "Soda": "Altavoz con pedidos".) Panel de intercomunicador
# tipo "drive-thru", pensado para montarse en la pared o sobre
# SM_Counter_Soda_A. Caja + rejilla de altavoz + microfono pequeno.
# Pivote en el centro inferior de la caja (cara trasera contra la
# pared/mostrador, Y=0), para facilitar el montaje en Unreal.

BOX_W = 0.18
BOX_D = 0.08
BOX_H = 0.22

GRILLE_MARGIN = 0.02
GRILLE_H = 0.14
GRILLE_DEPTH = 0.004

MIC_RADIUS = 0.01
MIC_LEN = 0.03

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


def add_cyl(name, radius, depth, loc, target_list):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    target_list.append(obj)
    return obj


add_box("Box", BOX_W, BOX_D, BOX_H, (0.0, 0.0, BOX_H / 2.0), parts)

grille_w = BOX_W - GRILLE_MARGIN * 2.0
grille_top = BOX_H - GRILLE_MARGIN
grille_bottom = grille_top - GRILLE_H
grille_z = (grille_top + grille_bottom) / 2.0
grille_y = -BOX_D / 2.0 - GRILLE_DEPTH / 2.0
add_box("Grille", grille_w, GRILLE_DEPTH, GRILLE_H, (0.0, grille_y, grille_z), parts)

mic = add_cyl("Mic", MIC_RADIUS, MIC_LEN,
              (0.0, -BOX_D / 2.0 - MIC_LEN / 2.0, GRILLE_MARGIN + MIC_RADIUS + 0.03), parts)
mic.rotation_euler[0] = 1.5708

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_OrderSpeaker_Soda_A"
mesh_obj.data.name = "SM_OrderSpeaker_Soda_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_box = bpy.data.materials.new(name="M_Metal_OrderSpeakerBox")
mat_box.use_nodes = True
bsdf_bx = mat_box.node_tree.nodes.get("Principled BSDF")
if bsdf_bx:
    bsdf_bx.inputs["Base Color"].default_value = (0.65, 0.15, 0.12, 1.0)
    bsdf_bx.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_bx.inputs:
        bsdf_bx.inputs["Metallic"].default_value = 0.4

mat_grille = bpy.data.materials.new(name="M_Metal_OrderSpeakerGrille")
mat_grille.use_nodes = True
bsdf_gr = mat_grille.node_tree.nodes.get("Principled BSDF")
if bsdf_gr:
    bsdf_gr.inputs["Base Color"].default_value = (0.1, 0.1, 0.1, 1.0)
    bsdf_gr.inputs["Roughness"].default_value = 0.6
    if "Metallic" in bsdf_gr.inputs:
        bsdf_gr.inputs["Metallic"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_box)
mesh_obj.data.materials.append(mat_grille)

mesh = mesh_obj.data
grille_min_y = -BOX_D / 2.0 - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    near_grille = abs(cx) <= grille_w / 2.0 + 0.001 and grille_bottom - 0.001 <= cz <= grille_top + 0.001
    if cy < grille_min_y and near_grille:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, BOX_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_OrderSpeaker_Soda_A_00"
collision_obj.scale = (BOX_W, BOX_D, BOX_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_OrderSpeaker_Soda_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
