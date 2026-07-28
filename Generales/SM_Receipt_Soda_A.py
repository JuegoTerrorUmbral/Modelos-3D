import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Recibo de Nicolas, fechado en 1974, en la Soda de Estudios Generales
# (PRP-GEN-003). (Proyecto_Memoria_Definitivo_3_Dias_Terror_Intenso.txt,
# Capitulo 2, seccion "Soda": "Recibo de Nicolas fechado en 1974".)
# Prop suelto tipo recibo/ticket de papel, tamano tipico de recibo de
# caja registradora (~7x14 cm). Sin talla de texto/fecha (contenido de
# arte final via textura, no geometria), mismo criterio ya usado para
# SM_Photo_Expositor_Library_A.
# Pivote en el centro inferior, para apoyarse sobre una mesa/mostrador.

PAPER_W = 0.07
PAPER_D = 0.14
PAPER_THICK = 0.003

parts = []


def add_box(name, size_x, size_y, size_z, loc, target_list):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size_x, size_y, size_z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    target_list.append(obj)
    return obj


add_box("Paper", PAPER_W, PAPER_D, PAPER_THICK, (0.0, 0.0, PAPER_THICK / 2.0), parts)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_Receipt_Soda_A"
mesh_obj.data.name = "SM_Receipt_Soda_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_paper = bpy.data.materials.new(name="M_Paper_ReceiptSoda")
mat_paper.use_nodes = True
bsdf_pp = mat_paper.node_tree.nodes.get("Principled BSDF")
if bsdf_pp:
    bsdf_pp.inputs["Base Color"].default_value = (0.82, 0.79, 0.68, 1.0)
    bsdf_pp.inputs["Roughness"].default_value = 0.85

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_paper)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, PAPER_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_Receipt_Soda_A_00"
collision_obj.scale = (PAPER_W, PAPER_D, PAPER_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Generales\\SM_Receipt_Soda_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
