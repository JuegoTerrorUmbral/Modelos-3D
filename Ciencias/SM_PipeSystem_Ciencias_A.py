import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Sistema de tuberias de riego del Invernadero (Ciencias). Prop
# narrativo clave del Capitulo 6: "Plantas siguen tuberias". Tuberia
# principal horizontal montada en la pared a media altura, con 3
# bajantes verticales hacia el piso y soportes tipo abrazadera. Pivote
# en el piso, en el extremo izquierdo de la tuberia principal.

MAIN_LEN = 4.0
MAIN_HEIGHT = 2.2
MAIN_RADIUS = 0.045
DROP_RADIUS = 0.03
N_DROPS = 3

parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_cyl("MainPipe", MAIN_RADIUS, MAIN_LEN, (MAIN_LEN / 2.0, 0.0, MAIN_HEIGHT), parts,
        rot=(0.0, 1.5708, 0.0))

drop_spacing = MAIN_LEN / (N_DROPS + 1)
for i in range(N_DROPS):
    drop_x = drop_spacing * (i + 1)
    add_cyl("Drop_{:02d}".format(i), DROP_RADIUS, MAIN_HEIGHT, (drop_x, 0.0, MAIN_HEIGHT / 2.0), parts)
    add_box("Bracket_{:02d}".format(i), 0.10, 0.10, 0.04, (drop_x, -0.06, MAIN_HEIGHT), parts)

for i in range(2):
    b_x = 0.3 + i * (MAIN_LEN - 0.6)
    add_box("MainBracket_{:02d}".format(i), 0.08, 0.08, 0.04, (b_x, -0.06, MAIN_HEIGHT), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_PipeSystem_Ciencias_A"
mesh_obj.data.name = "SM_PipeSystem_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_pipe = bpy.data.materials.new(name="M_Metal_PipeSystem")
mat_pipe.use_nodes = True
bsdf_p = mat_pipe.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.35, 0.4, 0.38, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.55
    bsdf_p.inputs["Metallic"].default_value = 0.6

mat_bracket = bpy.data.materials.new(name="M_Metal_PipeBracket")
mat_bracket.use_nodes = True
bsdf_b = mat_bracket.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.1, 0.1, 0.1, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.6
    bsdf_b.inputs["Metallic"].default_value = 0.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_pipe)
mesh_obj.data.materials.append(mat_bracket)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < -0.03:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(MAIN_LEN / 2.0, -0.03, MAIN_HEIGHT / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_PipeSystem_Ciencias_A_00"
collision_obj.scale = (MAIN_LEN, 0.15, MAIN_HEIGHT)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_PipeSystem_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
