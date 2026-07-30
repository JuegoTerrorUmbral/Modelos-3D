import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Estanteria de periodicos encuadernados, Hemeroteca (Historia).
# Capitulo 13: "Periodicos futuros" -- uno de los volumenes (el mas a
# la derecha, arriba) se marca con un color distinto como el volumen
# narrativo especial que contiene fechas futuras. Modulo repetible.
# Pivote en el piso, centrado en el frente.

SHELF_W = 1.4
SHELF_D = 0.4
SHELF_H = 2.0
N_SHELVES = 4
N_VOLUMES = 6

parts = []
volume_parts = []
special_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Back", SHELF_W, 0.03, SHELF_H, (0.0, SHELF_D / 2.0 - 0.015, SHELF_H / 2.0), parts)
add_box("SideLeft", 0.03, SHELF_D, SHELF_H, (-SHELF_W / 2.0 + 0.015, 0.0, SHELF_H / 2.0), parts)
add_box("SideRight", 0.03, SHELF_D, SHELF_H, (SHELF_W / 2.0 - 0.015, 0.0, SHELF_H / 2.0), parts)

shelf_spacing = SHELF_H / N_SHELVES
shelf_zs = []
for i in range(N_SHELVES + 1):
    sz = shelf_spacing * i
    shelf_zs.append(sz)
    add_box("Shelf_{:02d}".format(i), SHELF_W - 0.06, SHELF_D - 0.2, 0.02,
            (0.0, 0.1, sz), parts)

vol_w = (SHELF_W - 0.1) / N_VOLUMES
for row in range(N_SHELVES):
    shelf_bottom_z = shelf_zs[row]
    vol_h = shelf_spacing - 0.05
    vol_z = shelf_bottom_z + vol_h / 2.0 + 0.02
    for col in range(N_VOLUMES):
        vx = -SHELF_W / 2.0 + 0.05 + vol_w / 2.0 + vol_w * col
        target = special_parts if (row == N_SHELVES - 1 and col == N_VOLUMES - 1) else volume_parts
        add_box("Volume_{:02d}_{:02d}".format(row, col), vol_w - 0.015, SHELF_D - 0.12, vol_h,
                (vx, -0.02, vol_z), target)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
frame_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in volume_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = volume_parts[0]
bpy.ops.object.join()
volume_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
special_parts[0].select_set(True)
bpy.context.view_layer.objects.active = special_parts[0]
special_obj = special_parts[0]

bpy.ops.object.select_all(action='DESELECT')
frame_obj.select_set(True)
volume_obj.select_set(True)
special_obj.select_set(True)
bpy.context.view_layer.objects.active = frame_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_NewspaperRack_Historia_A"
mesh_obj.data.name = "SM_NewspaperRack_Historia_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_NewspaperRack")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.38, 0.26, 0.16, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.6

mat_volume = bpy.data.materials.new(name="M_Paper_NewspaperVolume")
mat_volume.use_nodes = True
bsdf_v = mat_volume.node_tree.nodes.get("Principled BSDF")
if bsdf_v:
    bsdf_v.inputs["Base Color"].default_value = (0.55, 0.48, 0.35, 1.0)
    bsdf_v.inputs["Roughness"].default_value = 0.8

mat_special = bpy.data.materials.new(name="M_Paper_FutureNewspaperVolume")
mat_special.use_nodes = True
bsdf_s = mat_special.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.55, 0.15, 0.15, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.75

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)
mesh_obj.data.materials.append(mat_volume)
mesh_obj.data.materials.append(mat_special)

special_row = N_SHELVES - 1
special_col = N_VOLUMES - 1
special_x = -SHELF_W / 2.0 + 0.05 + vol_w / 2.0 + vol_w * special_col
special_z = shelf_zs[special_row] + (shelf_spacing - 0.05) / 2.0 + 0.02

mesh = mesh_obj.data
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    if cy < -0.05:
        if abs(cx - special_x) < vol_w / 2.0 and abs(cz - special_z) < (shelf_spacing - 0.05) / 2.0:
            poly.material_index = 2
        else:
            poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, SHELF_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_NewspaperRack_Historia_A_00"
collision_obj.scale = (SHELF_W, SHELF_D, SHELF_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Historia\\SM_NewspaperRack_Historia_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
