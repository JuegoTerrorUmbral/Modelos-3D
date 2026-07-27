import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Fotografia del Expositor, encontrada en el Sotano 1 de la Biblioteca
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 1,
# seccion "Sotano": "Fotografia del Expositor"). Prop suelto (no es un
# marco de pared), tamano de foto antigua de estudio, ~9x13 cm, con un
# borde de carton tipo foto vieja. La cara frontal usa un material
# placeholder (sepia); la imagen real del Expositor no se genera aqui
# (es contenido de arte/textura, no geometria), igual que el criterio
# ya usado para el relieve del Arbol del Conocimiento (ARC-GEN-001) y
# la escultura de la fuente (ARC-EXT-002): no se inventa por
# primitivas lo que necesita una pasada de arte final.
# Pivote: centro inferior, para apoyarse sobre una mesa o el piso del
# sotano tal como se encuentra en la escena.

CARD_W = 0.095
CARD_D = 0.135
CARD_THICK = 0.006

BORDER = 0.012
PHOTO_THICK = 0.001

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Card", CARD_W, CARD_D, CARD_THICK, (0.0, 0.0, CARD_THICK / 2.0), parts)

photo_w = CARD_W - BORDER * 2.0
photo_d = CARD_D - BORDER * 2.0
photo_z = CARD_THICK + PHOTO_THICK / 2.0
add_box("PhotoSurface", photo_w, photo_d, PHOTO_THICK, (0.0, 0.0, photo_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Photo_Expositor_Library_A"
mesh_obj.data.name = "SM_Photo_Expositor_Library_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_card = bpy.data.materials.new(name="M_Cardstock_PhotoBorder")
mat_card.use_nodes = True
bsdf_cd = mat_card.node_tree.nodes.get("Principled BSDF")
if bsdf_cd:
    bsdf_cd.inputs["Base Color"].default_value = (0.85, 0.80, 0.68, 1.0)
    bsdf_cd.inputs["Roughness"].default_value = 0.8

mat_photo = bpy.data.materials.new(name="M_PLACEHOLDER_PhotoExpositor")
mat_photo.use_nodes = True
bsdf_ph = mat_photo.node_tree.nodes.get("Principled BSDF")
if bsdf_ph:
    bsdf_ph.inputs["Base Color"].default_value = (0.85, 0.20, 0.75, 1.0)
    bsdf_ph.inputs["Roughness"].default_value = 0.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_card)
mesh_obj.data.materials.append(mat_photo)

mesh = mesh_obj.data
photo_z_min = CARD_THICK - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    within_photo_area = abs(cx) <= photo_w / 2.0 + 0.001 and abs(cy) <= photo_d / 2.0 + 0.001
    if cz > photo_z_min and within_photo_area:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (CARD_THICK + PHOTO_THICK) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Photo_Expositor_Library_A_00"
collision_obj.scale = (CARD_W, CARD_D, CARD_THICK + PHOTO_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_Photo_Expositor_Library_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
