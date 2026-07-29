import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Campana de extraccion de Quimica (Ciencias). Gabinete base + panel
# trasero + sash de vidrio fijo + ducto de extraccion superior. Pivote
# en el piso, centrado en el frente del gabinete.

CAB_W = 1.2
CAB_D = 0.65
CAB_H = 0.90
BACK_H = 1.6
SASH_H = 1.1
DUCT_SIZE = 0.30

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


add_box("CabinetBase", CAB_W, CAB_D, CAB_H, (0.0, 0.0, CAB_H / 2.0), parts)

back_z = CAB_H + BACK_H / 2.0
add_box("BackPanel", CAB_W, 0.05, BACK_H, (0.0, CAB_D / 2.0 - 0.025, back_z), parts)

side_h = SASH_H
side_z = CAB_H + side_h / 2.0
add_box("SideLeft", 0.04, CAB_D, side_h, (-CAB_W / 2.0 + 0.02, 0.0, side_z), parts)
add_box("SideRight", 0.04, CAB_D, side_h, (CAB_W / 2.0 - 0.02, 0.0, side_z), parts)
add_box("TopPanel", CAB_W, CAB_D, 0.06, (0.0, 0.0, CAB_H + side_h + 0.03), parts)

duct_z = CAB_H + side_h + 0.06 + DUCT_SIZE / 2.0
add_box("Duct", DUCT_SIZE, DUCT_SIZE, DUCT_SIZE, (0.0, CAB_D / 2.0 - DUCT_SIZE / 2.0 - 0.05, duct_z), parts)

sash_z = CAB_H + SASH_H / 2.0
add_box("Sash", CAB_W - 0.10, 0.02, SASH_H - 0.05, (0.0, -CAB_D / 2.0 + 0.03, sash_z), glass_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
body_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
body_obj.select_set(True)
glass_parts[0].select_set(True)
bpy.context.view_layer.objects.active = body_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_FumeHood_Ciencias_A"
mesh_obj.data.name = "SM_FumeHood_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_FumeHoodCabinet")
mat_body.use_nodes = True
bsdf_b = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.85, 0.85, 0.82, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.5
    bsdf_b.inputs["Metallic"].default_value = 0.3

mat_glass = bpy.data.materials.new(name="M_Glass_FumeHoodSash")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.8, 0.9, 0.92, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.1
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_glass)

mesh = mesh_obj.data
sash_min_y = -CAB_D / 2.0 + 0.005
sash_max_y = -CAB_D / 2.0 + 0.06
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if sash_min_y < cy < sash_max_y and cz > CAB_H + 0.01:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, (CAB_H + side_h) / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_FumeHood_Ciencias_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H + side_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_FumeHood_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
