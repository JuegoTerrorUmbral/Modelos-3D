import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Segmento modular de Calle secundaria (guion seccion 11, CALLES:
# "Calle secundaria: 5 a 6 m"). Ancho medio del rango (5.5 m) x 20 m de
# largo, pieza repetible. Asfalto simple, sin marcaje adicional (el
# pavimento definitivo del campus se resolvera en una pasada compartida).
# Convencion de ejes: X = ancho de la via, Y = largo.

WIDTH = 5.5
LENGTH = 20.0
FLOOR_THICK = 0.15

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
floor_obj = bpy.context.active_object
floor_obj.name = "SM_CalleSecundariaSegment_Exteriores_A"
floor_obj.scale = (WIDTH, LENGTH, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
floor_obj.data.name = "SM_CalleSecundariaSegment_Exteriores_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_asphalt = bpy.data.materials.new(name="M_PLACEHOLDER_Asfalto")
mat_asphalt.use_nodes = True
bsdf_a = mat_asphalt.node_tree.nodes.get("Principled BSDF")
if bsdf_a:
    bsdf_a.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf_a.inputs["Roughness"].default_value = 0.85
floor_obj.data.materials.clear()
floor_obj.data.materials.append(mat_asphalt)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, FLOOR_THICK / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_CalleSecundariaSegment_Exteriores_A_00"
collision_obj.scale = (WIDTH, LENGTH, FLOOR_THICK)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

blend_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_CalleSecundariaSegment_Exteriores_A.blend"
fbx_path = "C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Exteriores\\SM_CalleSecundariaSegment_Exteriores_A.fbx"
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.name.startswith("SM_") or obj.name.startswith("UCX_"):
        obj.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    global_scale=1.0,
    apply_unit_scale=True,
    apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    add_leaf_bones=False,
    bake_anim=False,
)

print("RESULT_NAME:", floor_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*floor_obj.dimensions))
