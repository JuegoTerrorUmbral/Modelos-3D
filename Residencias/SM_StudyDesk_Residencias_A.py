import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Escritorio + silla de estudio, Residencias (NUEVO, FUR-RES-008).
# El usuario pidio que cada habitacion (individual y doble) tenga
# escritorio con silla propios; en la doble van 2 instancias.
# (Guia_Dimensiones seccion 9: "Escritorio de oficina: 1.20 a 1.80 m
# ancho; 0.60 a 0.80 profundidad; 0.72 a 0.78 alto". Silla: SILLA DE
# ESTUDIANTE, 0.45-0.55 x 0.45-0.55, alto total 0.80-0.95, sin
# apoyabrazos, mismo criterio que SM_ComputerDesk_Library_A.)

DESK_W = 1.20
DESK_D = 0.60
DESK_H = 0.75
DESK_TOP_THICK = 0.04
LEG_SIZE = 0.05

CHAIR_SEAT_W = 0.48
CHAIR_SEAT_D = 0.48
CHAIR_SEAT_H = 0.45
CHAIR_BACK_H = 0.38

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


# --- escritorio ---
add_box("DeskTop", DESK_W, DESK_D, DESK_TOP_THICK,
        (0.0, 0.0, DESK_H - DESK_TOP_THICK / 2.0), parts)
half_dw = DESK_W / 2.0 - LEG_SIZE / 2.0 - 0.03
half_dd = DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.03
for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
    add_box("DeskLeg_{:02d}".format(i), LEG_SIZE, LEG_SIZE, DESK_H - DESK_TOP_THICK,
            (sx * half_dw, sy * half_dd, (DESK_H - DESK_TOP_THICK) / 2.0), parts)

# --- cajon simple marcado bajo la superficie ---
add_box("DrawerLine", DESK_W * 0.4, 0.01, 0.02,
        (0.0, -DESK_D / 2.0 - 0.005, DESK_H - DESK_TOP_THICK - 0.08), parts)

# --- silla, de cara al escritorio (respaldo hacia +Y, aleja del escritorio) ---
chair_parts = []
chair_y = DESK_D / 2.0 + 0.35
add_box("ChairSeat", CHAIR_SEAT_W, CHAIR_SEAT_D, 0.05,
        (0.0, 0.0, CHAIR_SEAT_H), chair_parts)
add_box("ChairBack", CHAIR_SEAT_W, 0.04, CHAIR_BACK_H,
        (0.0, CHAIR_SEAT_D / 2.0 - 0.02, CHAIR_SEAT_H + CHAIR_BACK_H / 2.0), chair_parts)
half_cw = CHAIR_SEAT_W / 2.0 - 0.04
half_cd = CHAIR_SEAT_D / 2.0 - 0.04
for j, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
    add_box("ChairLeg_{}".format(j), 0.04, 0.04, CHAIR_SEAT_H,
            (sx * half_cw, sy * half_cd, CHAIR_SEAT_H / 2.0), chair_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in chair_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = chair_parts[0]
bpy.ops.object.join()
chair = bpy.context.active_object
chair.name = "Chair"
# el respaldo se construyo en +Y (lejos del escritorio, en Y=0); sin
# rotacion extra la silla ya queda de cara al escritorio (mismo criterio
# ya corregido en SM_ComputerDesk_Library_A).
bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
chair.location = (0.0, chair_y, 0.0)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
parts.append(chair)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_StudyDesk_Residencias_A"
mesh_obj.data.name = "SM_StudyDesk_Residencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_wood = bpy.data.materials.new(name="M_Wood_StudyDesk")
mat_wood.use_nodes = True
bsdf_w = mat_wood.node_tree.nodes.get("Principled BSDF")
if bsdf_w:
    bsdf_w.inputs["Base Color"].default_value = (0.5, 0.48, 0.44, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_wood)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_StudyDesk_Residencias_A_00"
collision_obj.scale = (DESK_W, DESK_D, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_StudyDesk_Residencias_A.blend")

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Residencias\\SM_StudyDesk_Residencias_A.fbx",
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
