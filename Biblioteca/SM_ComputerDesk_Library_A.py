import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Escritorio de computadora + monitor + silla para la Sala de
# Computadoras de la Biblioteca (FUR-LIB-011). Modulo repetible: la
# sala mide 8x10 m (SM_SalaComputadorasBlockout_Library_A), pensada
# para varias filas de este modulo.
# Escritorio simple (0.90 x 8.60... ancho 0.90 m, ver seccion de
# escritorios de la guia), monitor plano moderno (coincide con la nota
# de PRP-LIB-004 "Set de monitores... actualizado a 2026"), silla
# simple de 4 patas (SILLA DE ESTUDIANTE, sin apoyabrazos, para no
# repetir el diseno de oficina de SM_Chair_LibraryGuard_A).

DESK_W = 0.90
DESK_D = 0.55
DESK_H = 0.75
DESK_TOP_THICK = 0.04
LEG_SIZE = 0.05

MON_W = 0.36
MON_H = 0.22
MON_THICK = 0.03
STAND_W = 0.06
STAND_D = 0.06
STAND_H = 0.10

CHAIR_SEAT_W = 0.42
CHAIR_SEAT_D = 0.42
CHAIR_SEAT_H = 0.45
CHAIR_BACK_H = 0.40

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

# --- monitor: base + cuello + pantalla, contra el borde trasero del escritorio ---
mon_y = -DESK_D / 2.0 + 0.06
add_box("MonitorStand", STAND_W, STAND_D, STAND_H,
        (0.0, mon_y, DESK_H + STAND_H / 2.0), parts)
mon_z = DESK_H + STAND_H + MON_H / 2.0
add_box("MonitorScreen", MON_W, MON_THICK, MON_H, (0.0, mon_y, mon_z), parts)

# --- silla, de cara al escritorio (respaldo hacia -Y, aleja del escritorio) ---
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
# el respaldo ya se construyo en +Y (lejos del escritorio, que esta en
# Y=0); sin rotacion, la silla ya queda de cara al escritorio/monitor.
# (Fix: antes tenia una rotacion de 180 grados de mas, que la dejaba
# viendo para el otro lado, tal como lo detecto el usuario al revisar.)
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
mesh_obj.name = "SM_ComputerDesk_Library_A"
mesh_obj.data.name = "SM_ComputerDesk_Library_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_desk = bpy.data.materials.new(name="M_Wood_ComputerDesk")
mat_desk.use_nodes = True
bsdf_dk = mat_desk.node_tree.nodes.get("Principled BSDF")
if bsdf_dk:
    bsdf_dk.inputs["Base Color"].default_value = (0.55, 0.53, 0.50, 1.0)
    bsdf_dk.inputs["Roughness"].default_value = 0.6

mat_monitor = bpy.data.materials.new(name="M_Plastic_MonitorBlack")
mat_monitor.use_nodes = True
bsdf_mn = mat_monitor.node_tree.nodes.get("Principled BSDF")
if bsdf_mn:
    bsdf_mn.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    bsdf_mn.inputs["Roughness"].default_value = 0.35

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_desk)
mesh_obj.data.materials.append(mat_monitor)

mesh = mesh_obj.data
mon_min_z = DESK_H - 0.001
mon_min_x = -MON_W / 2.0 - 0.001
mon_max_x = MON_W / 2.0 + 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cx = sum(c.x for c in coords) / len(coords)
    cy = sum(c.y for c in coords) / len(coords)
    cz = sum(c.z for c in coords) / len(coords)
    near_monitor_xy = mon_min_x <= cx <= mon_max_x and (mon_y - STAND_D) <= cy <= (mon_y + STAND_D)
    if cz > mon_min_z and near_monitor_xy:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_ComputerDesk_Library_A_00"
collision_obj.scale = (DESK_W, DESK_D, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Biblioteca\\SM_ComputerDesk_Library_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
