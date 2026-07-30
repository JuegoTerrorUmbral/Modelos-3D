import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Terminal/nodo individual del Nucleo de la Rectoria (Capitulo 17:
# "Ocho terminales"). Modulo repetible x8 (uno por edificio del
# campus: Biblioteca, Generales, Educacion, Ingenieria, Ciencias,
# Medicina, Psicologia, Informatica/Auditorio). La diferenciacion
# por edificio se resuelve en Unreal con una instancia de material
# distinta sobre la etiqueta M_PLACEHOLDER_, no duplicando el asset.
#
# NOTA sobre materiales: en vez de clasificar poligonos por posicion
# despues del join (el metodo del bug conocido del proyecto: un
# umbral flojo pinto toda una pared de un rack de servidores), aqui
# se asigna el material a cada sub-objeto ANTES de unirlo. Blender
# conserva la asignacion por cara al hacer join, así que no hay
# ambiguedad posible aunque piezas pequenas queden pegadas a caras
# grandes.

PED_W = 0.5
PED_D = 0.5
PED_H = 0.92
BASE_H = 0.08

body_parts = []
glow_parts = []
label_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    target_list.append(obj)
    return obj


# Base y columna del pedestal
add_box("Base", PED_W, PED_W, BASE_H, (0.0, 0.0, BASE_H / 2.0), body_parts)
add_box("Pedestal", PED_W - 0.1, PED_D - 0.1, PED_H,
        (0.0, 0.0, BASE_H + PED_H / 2.0), body_parts)

# Pantalla inclinada en la parte superior, orientada hacia el jugador
# (frente en -Y) e inclinada hacia arriba (rotacion en X).
SCREEN_TILT = math.radians(-25.0)
add_box("Screen", 0.35, 0.03, 0.3, (0.0, -0.05, 1.15), glow_parts, rot=(SCREEN_TILT, 0.0, 0.0))

# Panel de luces indicadoras en el frente del pedestal, ligeramente
# separado de la cara (no pegado) para evitar ambiguedad visual.
front_y = -(PED_D - 0.1) / 2.0 - 0.008
for i in range(8):
    lx = -0.14 + i * (0.28 / 7.0)
    add_box("Light_{:02d}".format(i), 0.03, 0.01, 0.03, (lx, front_y, 0.75), glow_parts)

# Etiqueta placeholder (distintivo por edificio, se reemplaza en
# Unreal con una instancia de material por nodo).
add_box("Label", 0.22, 0.01, 0.09, (0.0, front_y + 0.002, 0.4), label_parts)

# Unir cada grupo con su material antes del join final.
def join_group(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.active_object


body_obj = join_group(body_parts)
glow_obj = join_group(glow_parts)
label_obj = join_group(label_parts)

mat_body = bpy.data.materials.new(name="M_Metal_TerminalBody")
mat_body.use_nodes = True
bsdf_body = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_body:
    bsdf_body.inputs["Base Color"].default_value = (0.35, 0.36, 0.38, 1.0)
    bsdf_body.inputs["Roughness"].default_value = 0.4
    bsdf_body.inputs["Metallic"].default_value = 0.6
body_obj.data.materials.clear()
body_obj.data.materials.append(mat_body)

mat_glow = bpy.data.materials.new(name="M_Emit_TerminalPanel")
mat_glow.use_nodes = True
bsdf_glow = mat_glow.node_tree.nodes.get("Principled BSDF")
if bsdf_glow:
    bsdf_glow.inputs["Base Color"].default_value = (0.1, 0.6, 0.8, 1.0)
    if "Emission Color" in bsdf_glow.inputs:
        bsdf_glow.inputs["Emission Color"].default_value = (0.2, 0.75, 1.0, 1.0)
        bsdf_glow.inputs["Emission Strength"].default_value = 3.0
glow_obj.data.materials.clear()
glow_obj.data.materials.append(mat_glow)

mat_label = bpy.data.materials.new(name="M_PLACEHOLDER_TerminalLabel")
mat_label.use_nodes = True
bsdf_label = mat_label.node_tree.nodes.get("Principled BSDF")
if bsdf_label:
    bsdf_label.inputs["Base Color"].default_value = (0.9, 0.05, 0.75, 1.0)
    bsdf_label.inputs["Roughness"].default_value = 0.6
label_obj.data.materials.clear()
label_obj.data.materials.append(mat_label)

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
glow_obj.select_set(True)
label_obj.select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Terminal_Rectoria_A"
mesh_obj.data.name = "SM_Terminal_Rectoria_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.65))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Terminal_Rectoria_A_00"
collision_obj.scale = (0.55, 0.55, 1.30)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_Terminal_Rectoria_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Rectoria\\SM_Terminal_Rectoria_A.fbx"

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
