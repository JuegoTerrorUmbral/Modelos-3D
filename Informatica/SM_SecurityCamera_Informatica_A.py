import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Camara de seguridad de techo, sala de Monitoreo (Informatica). Prop
# narrativo del Capitulo 10: "Camara muestra al jugador desde la misma
# habitacion". Soporte en angulo desde el techo + cuerpo + lente con
# luz indicadora roja. Pivote en el punto de montaje (techo, Z=0), el
# cuerpo cuelga hacia abajo.

MOUNT_LEN = 0.15
BODY_LEN = 0.22
BODY_R = 0.05
LENS_LEN = 0.06
LENS_R = 0.035

parts = []
lens_parts = []
light_parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


def add_sphere(name, radius, loc, target_list):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    target_list.append(obj)
    return obj


mount_z = -MOUNT_LEN / 2.0
add_cyl("MountPost", 0.02, MOUNT_LEN, (0.0, 0.0, mount_z), parts)

body_z = -MOUNT_LEN - BODY_R
add_cyl("Body", BODY_R, BODY_LEN, (0.0, 0.0, body_z), parts, rot=(1.5708, 0.0, 0.0))

lens_y = BODY_LEN / 2.0 + LENS_LEN / 2.0
add_cyl("Lens", LENS_R, LENS_LEN, (0.0, lens_y, body_z), lens_parts, rot=(1.5708, 0.0, 0.0))

light_y = lens_y + LENS_LEN / 2.0 + 0.005
add_sphere("IndicatorLight", 0.008, (BODY_R - 0.01, lens_y - 0.02, body_z + BODY_R - 0.01), light_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
lens_parts[0].select_set(True)
light_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_SecurityCamera_Informatica_A"
mesh_obj.data.name = "SM_SecurityCamera_Informatica_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Plastic_SecurityCameraBody")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.85, 0.83, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.4

mat_lens = bpy.data.materials.new(name="M_Glass_SecurityCameraLens")
mat_lens.use_nodes = True
bsdf_l = mat_lens.node_tree.nodes.get("Principled BSDF")
if bsdf_l:
    bsdf_l.inputs["Base Color"].default_value = (0.03, 0.05, 0.06, 1.0)
    bsdf_l.inputs["Roughness"].default_value = 0.1
    bsdf_l.inputs["Metallic"].default_value = 0.3

mat_indicator = bpy.data.materials.new(name="M_Emit_SecurityCameraIndicator")
mat_indicator.use_nodes = True
bsdf_i = mat_indicator.node_tree.nodes.get("Principled BSDF")
if bsdf_i:
    bsdf_i.inputs["Base Color"].default_value = (0.9, 0.1, 0.1, 1.0)
    if "Emission Color" in bsdf_i.inputs:
        bsdf_i.inputs["Emission Color"].default_value = (0.95, 0.1, 0.1, 1.0)
        bsdf_i.inputs["Emission Strength"].default_value = 3.0

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_lens)
mesh_obj.data.materials.append(mat_indicator)

mesh = mesh_obj.data
lens_min_y = lens_y - LENS_LEN / 2.0 + 0.001
ind_x = BODY_R - 0.01
ind_y = lens_y - 0.02
ind_z = body_z + BODY_R - 0.01
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if abs(cx - ind_x) < 0.012 and abs(cy - ind_y) < 0.012 and abs(cz - ind_z) < 0.012:
        poly.material_index = 2
    elif cy > lens_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, body_z))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_SecurityCamera_Informatica_A_00"
collision_obj.scale = (BODY_R * 2.0, BODY_LEN + LENS_LEN, BODY_R * 2.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Informatica\\SM_SecurityCamera_Informatica_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
