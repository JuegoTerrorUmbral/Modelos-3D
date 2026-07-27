import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Registro de la muerte misteriosa del Expositor, decadas atras,
# encontrado en el Sotano 1 de la Biblioteca (Proyecto_Memoria_
# Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 1, seccion "Sotano").
# Prop suelto tipo carpeta/legajo viejo de archivo administrativo:
# tapas + bloque de paginas, tamano legal (~24x32 cm), cerrado, apoyado
# sobre una mesa o estante. Sin talla ni texto generado (eso es arte
# final); solo geometria y materiales base (tapa oscura tipo carton,
# paginas envejecidas).
# Pivote: centro inferior, para apoyarse sobre una superficie.

BOOK_W = 0.24
BOOK_D = 0.32
COVER_THICK = 0.006
PAGES_THICK = 0.015
PAGES_MARGIN = 0.006

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("CoverBottom", BOOK_W, BOOK_D, COVER_THICK, (0.0, 0.0, COVER_THICK / 2.0), parts)

pages_w = BOOK_W - PAGES_MARGIN * 2.0
pages_d = BOOK_D - PAGES_MARGIN * 2.0
pages_z = COVER_THICK + PAGES_THICK / 2.0
add_box("Pages", pages_w, pages_d, PAGES_THICK, (0.0, 0.0, pages_z), parts)

cover_top_z = COVER_THICK + PAGES_THICK + COVER_THICK / 2.0
add_box("CoverTop", BOOK_W, BOOK_D, COVER_THICK, (0.0, 0.0, cover_top_z), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_DeathRecord_Library_A"
mesh_obj.data.name = "SM_DeathRecord_Library_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_cover = bpy.data.materials.new(name="M_Cardboard_RecordCover")
mat_cover.use_nodes = True
bsdf_cv = mat_cover.node_tree.nodes.get("Principled BSDF")
if bsdf_cv:
    bsdf_cv.inputs["Base Color"].default_value = (0.32, 0.14, 0.10, 1.0)
    bsdf_cv.inputs["Roughness"].default_value = 0.75

mat_pages = bpy.data.materials.new(name="M_Paper_RecordPages")
mat_pages.use_nodes = True
bsdf_pg = mat_pages.node_tree.nodes.get("Principled BSDF")
if bsdf_pg:
    bsdf_pg.inputs["Base Color"].default_value = (0.80, 0.74, 0.58, 1.0)
    bsdf_pg.inputs["Roughness"].default_value = 0.9

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_cover)
mesh_obj.data.materials.append(mat_pages)

mesh = mesh_obj.data
pages_z_min = COVER_THICK - 0.001
pages_z_max = COVER_THICK + PAGES_THICK + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if pages_z_min <= cz <= pages_z_max:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, cover_top_z / 2.0 + COVER_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_DeathRecord_Library_A_00"
collision_obj.scale = (BOOK_W, BOOK_D, cover_top_z + COVER_THICK / 2.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_DeathRecord_Library_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
