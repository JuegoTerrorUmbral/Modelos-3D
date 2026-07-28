import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Alarma de pared del edificio de Educacion (PRP-EDU-002).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 3,
# seccion "Eventos": "Alarma".) Campana de alarma tipo incendio, con
# caja de montaje. El sonido/parpadeo es logica de Unreal, no
# geometria.
# Pivote en el piso, centrado en el ancho, contra la pared (Y=0 =
# cara trasera de la caja).

BOX_W = 0.14
BOX_D = 0.06
BOX_H = 0.14
CENTER_Z = 2.20

BELL_RADIUS = 0.08
BELL_DEPTH = 0.05

LIGHT_RADIUS = 0.02
LIGHT_DEPTH = 0.02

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


add_box("Box", BOX_W, BOX_D, BOX_H, (0.0, BOX_D / 2.0, CENTER_Z), parts)

bell = add_cyl("Bell", BELL_RADIUS, BELL_DEPTH,
               (0.0, BOX_D + BELL_DEPTH / 2.0, CENTER_Z), parts)
bell.rotation_euler[0] = 1.5708

light = add_cyl("Light", LIGHT_RADIUS, LIGHT_DEPTH,
                (0.0, BOX_D + BELL_DEPTH + LIGHT_DEPTH / 2.0, CENTER_Z), parts)
light.rotation_euler[0] = 1.5708

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Alarm_Educacion_A"
mesh_obj.data.name = "SM_Alarm_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_box = bpy.data.materials.new(name="M_Plastic_AlarmBox")
mat_box.use_nodes = True
bsdf_bx = mat_box.node_tree.nodes.get("Principled BSDF")
if bsdf_bx:
    bsdf_bx.inputs["Base Color"].default_value = (0.75, 0.05, 0.04, 1.0)
    bsdf_bx.inputs["Roughness"].default_value = 0.5

mat_light = bpy.data.materials.new(name="M_Glass_AlarmLight")
mat_light.use_nodes = True
bsdf_lt = mat_light.node_tree.nodes.get("Principled BSDF")
if bsdf_lt:
    bsdf_lt.inputs["Base Color"].default_value = (0.95, 0.85, 0.4, 1.0)
    bsdf_lt.inputs["Roughness"].default_value = 0.1

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_box)
mesh_obj.data.materials.append(mat_light)

mesh = mesh_obj.data
# el limite de la campana (radio BELL_RADIUS) y el de la luz (radio
# LIGHT_RADIUS, mas chico) coinciden exactamente en Y=BOX_D+BELL_DEPTH
# (la cara frontal de la campana y la cara trasera de la luz son
# coplanares). Un umbral solo en Y clasificaba tambien la cara
# frontal de la campana como "luz". Se agrega un limite estricto (Y
# mayor, no >=) mas un radio maximo para no atrapar la cara frontal,
# mucho mas ancha, de la campana.
light_min_y = BOX_D + BELL_DEPTH + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy > light_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(0.0, (BOX_D + BELL_DEPTH) / 2.0, CENTER_Z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Alarm_Educacion_A_00"
collision_obj.scale = (BELL_RADIUS * 2.0, BOX_D + BELL_DEPTH, BELL_RADIUS * 2.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_Alarm_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
