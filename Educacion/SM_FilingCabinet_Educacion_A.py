import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Archivero del archivo del edificio de Educacion (FUR-EDU-003).
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion
# "ARCHIVERO": SM_FilingCabinet_A + gavetas.) Aqui se modelan las
# gavetas como caras/frentes fijos (no piezas separadas que se abran),
# ya que no hay un evento narrativo que requiera abrirlas.
# Pivote en el piso, cara frontal (gavetas) hacia -Y.

CAB_W = 0.45
CAB_D = 0.60
CAB_H = 1.30
N_DRAWERS = 4
GAP = 0.01

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


add_box("Body", CAB_W, CAB_D, CAB_H, (0.0, 0.0, CAB_H / 2.0))

drawer_h = (CAB_H - GAP * (N_DRAWERS + 1)) / N_DRAWERS
front_y = -CAB_D / 2.0 - 0.005
for i in range(N_DRAWERS):
    z = GAP + i * (drawer_h + GAP) + drawer_h / 2.0
    add_box("DrawerFront_{}".format(i), CAB_W - 0.03, 0.01, drawer_h, (0.0, front_y, z))
    add_box("Handle_{}".format(i), 0.12, 0.02, 0.02, (0.0, front_y - 0.015, z))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_FilingCabinet_Educacion_A"
mesh_obj.data.name = "SM_FilingCabinet_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_body = bpy.data.materials.new(name="M_Metal_FilingCabinetBody")
mat_body.use_nodes = True
bsdf_bd = mat_body.node_tree.nodes.get("Principled BSDF")
if bsdf_bd:
    bsdf_bd.inputs["Base Color"].default_value = (0.55, 0.55, 0.57, 1.0)
    bsdf_bd.inputs["Roughness"].default_value = 0.5
    if "Metallic" in bsdf_bd.inputs:
        bsdf_bd.inputs["Metallic"].default_value = 0.6

mat_drawer = bpy.data.materials.new(name="M_Metal_FilingCabinetDrawer")
mat_drawer.use_nodes = True
bsdf_dr = mat_drawer.node_tree.nodes.get("Principled BSDF")
if bsdf_dr:
    bsdf_dr.inputs["Base Color"].default_value = (0.30, 0.32, 0.35, 1.0)
    bsdf_dr.inputs["Roughness"].default_value = 0.4
    if "Metallic" in bsdf_dr.inputs:
        bsdf_dr.inputs["Metallic"].default_value = 0.6

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_body)
mesh_obj.data.materials.append(mat_drawer)

mesh = mesh_obj.data
drawer_min_y = -CAB_D / 2.0 - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cy = sum(c.y for c in coords) / len(coords)
    if cy < drawer_min_y:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, CAB_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_FilingCabinet_Educacion_A_00"
collision_obj.scale = (CAB_W, CAB_D, CAB_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_FilingCabinet_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
