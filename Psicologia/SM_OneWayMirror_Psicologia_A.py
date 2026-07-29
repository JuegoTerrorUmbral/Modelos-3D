import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Espejo unidireccional de la Camara de Gesell (Psicologia). Prop
# narrativo central del Capitulo 9 ("Grupo de observadores" mira desde
# el otro lado). Marco empotrable en pared + panel de vidrio espejado.
# Pivote en el piso, centrado en el frente del marco (cara del lado
# observado).

MIRROR_W = 2.0
MIRROR_H = 1.4
SILL_Z = 0.9
FRAME_THICK = 0.08
GLASS_THICK = 0.02

parts = []
glass_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


center_z = SILL_Z + MIRROR_H / 2.0
add_box("FrameTop", MIRROR_W + FRAME_THICK * 2.0, FRAME_THICK, FRAME_THICK,
        (0.0, 0.0, SILL_Z + MIRROR_H + FRAME_THICK / 2.0), parts)
add_box("FrameBottom", MIRROR_W + FRAME_THICK * 2.0, FRAME_THICK, FRAME_THICK,
        (0.0, 0.0, SILL_Z - FRAME_THICK / 2.0), parts)
for side in (-1.0, 1.0):
    fx = side * (MIRROR_W / 2.0 + FRAME_THICK / 2.0)
    add_box("FrameSide_{}".format(side), FRAME_THICK, FRAME_THICK, MIRROR_H + FRAME_THICK * 2.0,
            (fx, 0.0, center_z), parts)

add_box("Glass", MIRROR_W, GLASS_THICK, MIRROR_H, (0.0, 0.0, center_z), glass_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
glass_parts[0].select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_OneWayMirror_Psicologia_A"
mesh_obj.data.name = "SM_OneWayMirror_Psicologia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_frame = bpy.data.materials.new(name="M_Wood_OneWayMirrorFrame")
mat_frame.use_nodes = True
bsdf_fr = mat_frame.node_tree.nodes.get("Principled BSDF")
if bsdf_fr:
    bsdf_fr.inputs["Base Color"].default_value = (0.3, 0.2, 0.13, 1.0)
    bsdf_fr.inputs["Roughness"].default_value = 0.55

mat_glass = bpy.data.materials.new(name="M_Glass_OneWayMirror")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.55, 0.58, 0.6, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.05
    bsdf_g.inputs["Metallic"].default_value = 0.4
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.4

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_frame)
mesh_obj.data.materials.append(mat_glass)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx) < MIRROR_W / 2.0 - 0.01 and SILL_Z + 0.01 < cz < SILL_Z + MIRROR_H - 0.01:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, center_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_OneWayMirror_Psicologia_A_00"
collision_obj.scale = (MIRROR_W + FRAME_THICK * 2.0, 0.10, MIRROR_H + FRAME_THICK * 2.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Psicologia\\SM_OneWayMirror_Psicologia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
