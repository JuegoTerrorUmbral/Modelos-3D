import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Linterna que el guarda protector entrega a los jugadores (PRP-EXT-002).
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, Capitulo 2:
# "El guarda protector entrega linternas".)
# Linterna de mano tipica: cuerpo cilindrico + cabezal mas ancho para
# el lente. Tamano real de una linterna de mano (~18 cm de largo).
# Pivote en el piso, para apoyarse de pie sobre la tapa trasera (como
# se guarda normalmente), o para tomarla desde un estante/mesa.

BODY_RADIUS = 0.018
BODY_LEN = 0.13

HEAD_RADIUS = 0.024
HEAD_LEN = 0.035

LENS_RADIUS = 0.021
LENS_THICK = 0.004

BUTTON_RADIUS = 0.006
BUTTON_LEN = 0.006

parts = []


def add_cyl(name, radius, depth, loc, target_list):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    target_list.append(obj)
    return obj


add_cyl("Body", BODY_RADIUS, BODY_LEN, (0.0, 0.0, BODY_LEN / 2.0), parts)
add_cyl("Head", HEAD_RADIUS, HEAD_LEN, (0.0, 0.0, BODY_LEN + HEAD_LEN / 2.0), parts)
add_cyl("Lens", LENS_RADIUS, LENS_THICK,
        (0.0, 0.0, BODY_LEN + HEAD_LEN + LENS_THICK / 2.0), parts)
button = add_cyl("Button", BUTTON_RADIUS, BUTTON_LEN,
                  (0.0, BODY_RADIUS + 0.001, BODY_LEN * 0.55), parts)
button.rotation_euler[0] = 1.5708  # tumbar el cilindro para que sobresalga en Y

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Flashlight_Plaza_A"
mesh_obj.data.name = "SM_Flashlight_Plaza_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_FlashlightBody")
mat_body.use_nodes = True
bsdf_bd = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_bd:
    bsdf_bd.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf_bd.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_bd.inputs:
        bsdf_bd.inputs["Metallic"].default_value = 0.2

mat_lens = bpy.data.materials.new(name="M_Glass_FlashlightLens")
mat_lens.use_nodes = True
bsdf_ln = mat_lens.node_tree.nodes.get("Principled BSDF")
if bsdf_ln:
    bsdf_ln.inputs["Base Color"].default_value = (0.85, 0.85, 0.80, 1.0)
    bsdf_ln.inputs["Roughness"].default_value = 0.15

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_lens)

mesh = mesh_obj.data
lens_z_min = BODY_LEN + HEAD_LEN - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > lens_z_min:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(0.0, 0.0, (BODY_LEN + HEAD_LEN) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Flashlight_Plaza_A_00"
collision_obj.scale = (HEAD_RADIUS * 2.0, HEAD_RADIUS * 2.0, BODY_LEN + HEAD_LEN)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Plaza\\SM_Flashlight_Plaza_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
