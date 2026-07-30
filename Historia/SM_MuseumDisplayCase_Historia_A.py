import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Vitrina de evidencia, Museo (Historia). Prop narrativo del Capitulo
# 13: "Evidencia anterior a 1974". Base solida + caja de vidrio + un
# objeto placeholder adentro. Pivote en el piso, centrado.

BASE_W = 0.8
BASE_D = 0.6
BASE_H = 0.85
GLASS_H = 0.5

parts = []
glass_parts = []
item_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Base", BASE_W, BASE_D, BASE_H, (0.0, 0.0, BASE_H / 2.0), parts)

glass_z = BASE_H + GLASS_H / 2.0
gw = BASE_W - 0.06
gd = BASE_D - 0.06
gt = 0.01
add_box("Glass_Front", gw, gt, GLASS_H, (0.0, -gd / 2.0, glass_z), glass_parts)
add_box("Glass_Back", gw, gt, GLASS_H, (0.0, gd / 2.0, glass_z), glass_parts)
add_box("Glass_Left", gt, gd, GLASS_H, (-gw / 2.0, 0.0, glass_z), glass_parts)
add_box("Glass_Right", gt, gd, GLASS_H, (gw / 2.0, 0.0, glass_z), glass_parts)
add_box("Glass_Top", gw, gd, 0.01, (0.0, 0.0, BASE_H + GLASS_H), glass_parts)

add_box("EvidenceItem", 0.2, 0.15, 0.1, (0.0, 0.0, BASE_H + 0.05), item_parts)

bpy.ops.object.select_all(action='DESELECT')
parts[0].select_set(True)
bpy.context.view_layer.objects.active = parts[0]
base_obj = parts[0]

bpy.ops.object.select_all(action='DESELECT')
for p in glass_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = glass_parts[0]
bpy.ops.object.join()
glass_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
base_obj.select_set(True)
glass_obj.select_set(True)
item_parts[0].select_set(True)
bpy.context.view_layer.objects.active = base_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MuseumDisplayCase_Historia_A"
mesh_obj.data.name = "SM_MuseumDisplayCase_Historia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_base = bpy.data.materials.new(name="M_Wood_MuseumDisplayCaseBase")
mat_base.use_nodes = True
bsdf_b = mat_base.node_tree.nodes.get("Principled BSDF")
if bsdf_b:
    bsdf_b.inputs["Base Color"].default_value = (0.3, 0.2, 0.13, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.55

mat_glass = bpy.data.materials.new(name="M_Glass_MuseumDisplayCase")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.85, 0.9, 0.92, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.05
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.9

mat_item = bpy.data.materials.new(name="M_PLACEHOLDER_EvidenceItem")
mat_item.use_nodes = True
bsdf_i = mat_item.node_tree.nodes.get("Principled BSDF")
if bsdf_i:
    bsdf_i.inputs["Base Color"].default_value = (0.5, 0.45, 0.3, 1.0)
    bsdf_i.inputs["Roughness"].default_value = 0.7

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_base)
mesh_obj.data.materials.append(mat_glass)
mesh_obj.data.materials.append(mat_item)

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    if cz > BASE_H + 0.001:
        if abs(cx) < 0.11 and abs(cy) < 0.08 and cz < BASE_H + 0.11:
            poly.material_index = 2
        else:
            poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, BASE_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MuseumDisplayCase_Historia_A_00"
collision_obj.scale = (BASE_W, BASE_D, BASE_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Historia\\SM_MuseumDisplayCase_Historia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
