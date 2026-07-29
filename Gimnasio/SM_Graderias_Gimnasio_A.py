import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Graderias del Gimnasio (PRP-GYM-005): 40 x 10 m.
# (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt, seccion
# 10.15: "Graderias: 40 x 10 m".) Estructura escalonada DENTRO de la
# nave principal del Gimnasio (ARC-GYM-001), no un cuarto con puerta
# propia. Pivote en el piso, en el borde delantero (el escalon mas
# bajo, junto a la cancha).

GRADERIA_W = 40.0
GRADERIA_D = 10.0
N_STEPS = 6
STEP_H = 0.45
STEP_D = GRADERIA_D / N_STEPS

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


for i in range(N_STEPS):
    step_top_z = (i + 1) * STEP_H
    step_h = step_top_z
    step_center_y = i * STEP_D + STEP_D / 2.0
    add_box("Step_{:02d}".format(i), GRADERIA_W, STEP_D, step_h,
            (0.0, step_center_y, step_h / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Graderias_Gimnasio_A"
mesh_obj.data.name = "SM_Graderias_Gimnasio_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat = bpy.data.materials.new(name="M_Concrete_Graderias")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.58, 0.56, 0.53, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.7
mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat)

bpy.ops.mesh.primitive_cube_add(
    size=1.0, location=(0.0, GRADERIA_D / 2.0, N_STEPS * STEP_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Graderias_Gimnasio_A_00"
collision_obj.scale = (GRADERIA_W, GRADERIA_D, N_STEPS * STEP_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Gimnasio\\SM_Graderias_Gimnasio_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
