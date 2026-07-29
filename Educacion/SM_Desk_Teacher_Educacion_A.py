import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Escritorio del profesor (FUR-EDU-001), aula del edificio de Educacion.
# Mismo diseno que SM_Desk_Teacher_Aula_A.py (Generales), solo
# renombrado para la zona EDU (edificio distinto).
# (Guia_Dimensiones_Blender_Unreal_Proyecto_Memoria.txt, seccion 7:
# "ESCRITORIO DE PROFESOR: recomendado 1.40 x 0.70 x 0.75 m".)

DESK_W = 1.40
DESK_D = 0.70
DESK_H = 0.75
TOP_THICK = 0.04
LEG_SIZE = 0.06

DRAWER_W = 0.36
DRAWER_D = DESK_D - 0.06
DRAWER_H = 0.30

parts = []


def add_box(name, size_x, size_y, size_z, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(obj)
    return obj


add_box("Top", DESK_W, DESK_D, TOP_THICK, (0.0, 0.0, DESK_H - TOP_THICK / 2.0))

half_w = DESK_W / 2.0 - LEG_SIZE / 2.0 - 0.02
half_d = DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.02
for sx, sy in ((-1, -1), (-1, 1)):
    add_box("Leg_{}_{}".format(sx, sy), LEG_SIZE, LEG_SIZE, DESK_H - TOP_THICK,
            (sx * half_w, sy * half_d, (DESK_H - TOP_THICK) / 2.0))

drawer_x = DESK_W / 2.0 - DRAWER_W / 2.0 - 0.02
add_box("DrawerBlock", DRAWER_W, DRAWER_D, DRAWER_H,
        (drawer_x, 0.0, DESK_H - TOP_THICK - DRAWER_H / 2.0))
add_box("Leg_DrawerSupport", LEG_SIZE, LEG_SIZE, DESK_H - TOP_THICK - DRAWER_H,
        (drawer_x + DRAWER_W / 2.0 - LEG_SIZE / 2.0, DESK_D / 2.0 - LEG_SIZE / 2.0 - 0.02,
         (DESK_H - TOP_THICK - DRAWER_H) / 2.0))

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Desk_Teacher_Educacion_A"
mesh_obj.data.name = "SM_Desk_Teacher_Educacion_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new(name="M_Wood_Dark_TeacherDeskEdu")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.22, 0.14, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, DESK_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Desk_Teacher_Educacion_A_00"
collision_obj.scale = (DESK_W, DESK_D, DESK_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Educacion\\SM_Desk_Teacher_Educacion_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
