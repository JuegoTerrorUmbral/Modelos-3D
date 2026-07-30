import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Anillo de sensores alrededor de "Nicolas dentro de sensores"
# (Capitulo 17, Nucleo). Aro de piso (radio 2 m) + 8 postes
# verticales con panel/camara en la punta, todos inclinados hacia el
# centro donde estaria Nicolas. El numero de postes (8) hace eco
# visual deliberado de los "ocho terminales" / ocho nodos del mismo
# capitulo, aunque es un prop narrativo distinto.
#
# Materiales asignados por sub-objeto antes del join final (evita el
# bug de clasificacion por posicion documentado en el proyecto).

RING_R = 2.0
RING_TUBE = 0.05
POST_R = 0.07
POST_H = 2.2
N_POSTS = 8

body_parts = []
lens_parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


# Aro de piso que conecta los postes.
bpy.ops.mesh.primitive_torus_add(location=(0.0, 0.0, RING_TUBE),
                                  major_radius=RING_R, minor_radius=RING_TUBE)
ring_obj0 = bpy.context.active_object
ring_obj0.name = "Ring"
body_parts.append(ring_obj0)

post_positions = []
for i in range(N_POSTS):
    theta = math.radians(i * (360.0 / N_POSTS))
    px = RING_R * math.sin(theta)
    py = -RING_R * math.cos(theta)
    post_positions.append((theta, px, py))
    add_cyl("Post_{:02d}".format(i), POST_R, POST_H, (px, py, POST_H / 2.0), body_parts)

# Paneles/camaras en la punta de cada poste, apuntando hacia el
# centro y ligeramente hacia abajo (donde estaria la cabeza/torso de
# Nicolas). Formula de orientacion: normal frontal local (0,-1,0);
# tras Rz(theta - 90) queda apuntando hacia el centro del aro.
PANEL_Z = 1.95
TILT_DOWN = math.radians(20.0)
for i, (theta, px, py) in enumerate(post_positions):
    inward_x = -math.cos(theta)
    inward_y = -math.sin(theta)
    panel_x = px + inward_x * 0.10
    panel_y = py + inward_y * 0.10
    phi = theta - math.radians(90.0)
    add_box("Panel_{:02d}".format(i), 0.18, 0.10, 0.15, (panel_x, panel_y, PANEL_Z), body_parts,
            rot=(TILT_DOWN, 0.0, phi))
    lens_x = panel_x + inward_x * 0.06
    lens_y = panel_y + inward_y * 0.06
    add_sphere("Lens_{:02d}".format(i), 0.03, (lens_x, lens_y, PANEL_Z - 0.02), lens_parts)


def join_group(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.active_object


body_obj = join_group(body_parts)
lens_obj = join_group(lens_parts)

mat_body = bpy.data.materials.new(name="M_Metal_SensorPost")
mat_body.use_nodes = True
bsdf_body = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_body:
    bsdf_body.inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1.0)
    bsdf_body.inputs["Roughness"].default_value = 0.35
    bsdf_body.inputs["Metallic"].default_value = 0.7
body_obj.data.materials.clear()
body_obj.data.materials.append(mat_body)

mat_lens = bpy.data.materials.new(name="M_Emit_SensorLens")
mat_lens.use_nodes = True
bsdf_lens = mat_lens.node_tree.nodes.get("Principled BSDF")
if bsdf_lens:
    bsdf_lens.inputs["Base Color"].default_value = (1.0, 0.05, 0.05, 1.0)
    if "Emission Color" in bsdf_lens.inputs:
        bsdf_lens.inputs["Emission Color"].default_value = (1.0, 0.08, 0.05, 1.0)
        bsdf_lens.inputs["Emission Strength"].default_value = 4.0
lens_obj.data.materials.clear()
lens_obj.data.materials.append(mat_lens)

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
lens_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SensorRing_Rectoria_A"
mesh_obj.data.name = "SM_SensorRing_Rectoria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

# Coleccion de colisiones: una caja por poste (el interior del aro
# debe quedar transitable para que el jugador llegue al centro).
for i, (theta, px, py) in enumerate(post_positions):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, POST_H / 2.0))
    collision_obj = bpy.context.active_object
    collision_obj.name = "UCX_SM_SensorRing_Rectoria_A_{:02d}".format(i)
    collision_obj.scale = (0.16, 0.16, POST_H)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    collision_obj.display_type = 'WIRE'
    collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_SensorRing_Rectoria_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_SensorRing_Rectoria_A.fbx"

bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
