import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Mostrador de cocina/caja de la Soda (FUR-GEN-002), Estudios Generales.
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion 8,
# "MOSTRADOR": alto 1.00-1.10 m, profundidad 0.60-0.80 m, ancho modular
# 1.20-2.40 m. Se eligio el maximo del rango modular, 2.40 m, mas una
# zona de caja elevada de 0.60 m en un extremo.)

COUNTER_W = 2.40
COUNTER_D = 0.70
COUNTER_H = 1.05
TOP_THICK = 0.04
TOP_OVERHANG = 0.02

REGISTER_W = 0.60
REGISTER_D = 0.45
REGISTER_H = 0.16

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


# cuerpo del mostrador (base cerrada, estilo blockout)
add_box("Body", COUNTER_W, COUNTER_D, COUNTER_H - TOP_THICK,
        (0.0, 0.0, (COUNTER_H - TOP_THICK) / 2.0))

# tapa superior con pequeno vuelo
top_w = COUNTER_W + TOP_OVERHANG * 2.0
top_d = COUNTER_D + TOP_OVERHANG * 2.0
add_box("Top", top_w, top_d, TOP_THICK, (0.0, 0.0, COUNTER_H - TOP_THICK / 2.0))

# zona de caja registradora, elevada en el extremo derecho
register_x = COUNTER_W / 2.0 - REGISTER_W / 2.0 - 0.05
add_box("Register", REGISTER_W, REGISTER_D, REGISTER_H,
        (register_x, 0.0, COUNTER_H + REGISTER_H / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Counter_Soda_A"
mesh_obj.data.name = "SM_Counter_Soda_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_SodaFurniture")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.75, 0.15, 0.12, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.5

mat_top = bpy.data.materials.new(name="M_Metal_CounterTop")
mat_top.use_nodes = True
bsdf_t = mat_top.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.65, 0.65, 0.68, 1.0)
    bsdf_t.inputs["Roughness"].default_value = 0.35
    bsdf_t.inputs["Metallic"].default_value = 0.8

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_top)

mesh = mesh_obj.data
top_min_z = COUNTER_H - TOP_THICK
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > top_min_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, COUNTER_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Counter_Soda_A_00"
collision_obj.scale = (COUNTER_W, COUNTER_D, COUNTER_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_Counter_Soda_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
