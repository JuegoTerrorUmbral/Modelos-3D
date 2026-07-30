import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Monumento del memorial, Plaza Memorial (Centro Cultural y Memorial).
# Prop narrativo central del Dia 3 ("El memorial anade el nombre de
# Sharon y luego lo borra") y del Capitulo 12. Base + panel vertical
# con superficie de nombres en blanco (el texto es contenido dinamico
# gestionado en Unreal, no geometria). Pivote en el piso, centrado.

BASE_W = 1.5
BASE_D = 1.0
BASE_H = 0.3
PANEL_W = 1.2
PANEL_H = 1.8
PANEL_THICK = 0.15

parts = []
nameplate_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Base", BASE_W, BASE_D, BASE_H, (0.0, 0.0, BASE_H / 2.0), parts)

panel_z = BASE_H + PANEL_H / 2.0
add_box("Panel", PANEL_W, PANEL_THICK, PANEL_H, (0.0, 0.0, panel_z), parts)

nameplate_y = -PANEL_THICK / 2.0 - 0.01
add_box("NameSurface", PANEL_W - 0.1, 0.02, PANEL_H - 0.2, (0.0, nameplate_y, panel_z), nameplate_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
nameplate_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MemorialMonument_CentroCultural_A"
mesh_obj.data.name = "SM_MemorialMonument_CentroCultural_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_stone = bpy.data.materials.new(name="M_Stone_MemorialMonument")
mat_stone.use_nodes = True
bsdf_s = mat_stone.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.25, 0.25, 0.26, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.5
    bsdf_s.inputs["Metallic"].default_value = 0.1

mat_names = bpy.data.materials.new(name="M_PLACEHOLDER_MemorialNames")
mat_names.use_nodes = True
bsdf_n = mat_names.node_tree.nodes.get("Principled BSDF")
if bsdf_n:
    bsdf_n.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    bsdf_n.inputs["Roughness"].default_value = 0.3
    bsdf_n.inputs["Metallic"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_stone)
mesh_obj.data.materials.append(mat_names)

mesh = mesh_obj.data
name_max_y = -PANEL_THICK / 2.0
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < name_max_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (BASE_H + PANEL_H) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MemorialMonument_CentroCultural_A_00"
collision_obj.scale = (BASE_W, BASE_D, BASE_H + PANEL_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\CentroCultural\\SM_MemorialMonument_CentroCultural_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
