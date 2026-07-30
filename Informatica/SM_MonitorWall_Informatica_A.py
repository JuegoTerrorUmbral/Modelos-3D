import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Muro de monitores de vigilancia, sala de Monitoreo (Informatica).
# Capitulo 10: "Rostros en monitores", "Camara muestra al jugador
# desde la misma habitacion". Grilla de 3x2 monitores sobre un panel
# de montaje. Pivote en el piso, centrado en el frente del panel.

GRID_COLS = 3
GRID_ROWS = 2
SCREEN_W = 0.5
SCREEN_H = 0.32
GAP = 0.06
PANEL_THICK = 0.05
BOTTOM_Z = 1.0

parts = []
screen_parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


total_w = GRID_COLS * SCREEN_W + (GRID_COLS - 1) * GAP
total_h = GRID_ROWS * SCREEN_H + (GRID_ROWS - 1) * GAP

add_box("Panel", total_w + 0.1, PANEL_THICK, total_h + 0.1,
        (0.0, PANEL_THICK / 2.0, BOTTOM_Z + total_h / 2.0), parts)

for r in range(GRID_ROWS):
    for c in range(GRID_COLS):
        sx = -total_w / 2.0 + SCREEN_W / 2.0 + c * (SCREEN_W + GAP)
        sz = BOTTOM_Z + SCREEN_H / 2.0 + r * (SCREEN_H + GAP)
        add_box("Screen_{:02d}_{:02d}".format(r, c), SCREEN_W, 0.02, SCREEN_H, (sx, -0.02, sz), screen_parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
panel_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
for p in screen_parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = screen_parts[0]
bpy.ops.object.join()
screen_obj = bpy.context.active_object

bpy.ops.object.select_all(action='DESELECT')
panel_obj.select_set(True)
screen_obj.select_set(True)
bpy.context.view_layer.objects.active = panel_obj
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_MonitorWall_Informatica_A"
mesh_obj.data.name = "SM_MonitorWall_Informatica_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_panel = bpy.data.materials.new(name="M_Metal_MonitorWallPanel")
mat_panel.use_nodes = True
bsdf_p = mat_panel.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.12, 0.12, 0.13, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.5
    bsdf_p.inputs["Metallic"].default_value = 0.4

mat_screen = bpy.data.materials.new(name="M_Emit_MonitorWallScreen")
mat_screen.use_nodes = True
bsdf_s = mat_screen.node_tree.nodes.get("Principled BSDF")
if bsdf_s:
    bsdf_s.inputs["Base Color"].default_value = (0.05, 0.05, 0.07, 1.0)
    if "Emission Color" in bsdf_s.inputs:
        bsdf_s.inputs["Emission Color"].default_value = (0.3, 0.6, 0.4, 1.0)
        bsdf_s.inputs["Emission Strength"].default_value = 1.3

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_panel)
mesh_obj.data.materials.append(mat_screen)

mesh = mesh_obj.data
screen_max_y = -0.005
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < screen_max_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, PANEL_THICK / 2.0, BOTTOM_Z + total_h / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_MonitorWall_Informatica_A_00"
collision_obj.scale = (total_w + 0.1, PANEL_THICK + 0.05, total_h + 0.1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Informatica\\SM_MonitorWall_Informatica_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
