import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'

# Soporte con prisma optico (Ciencias, Optica). Prop narrativo clave
# del Capitulo 6: "Figura solo visible en prismas". Pedestal cilindrico
# con un prisma triangular de vidrio acostado encima (cilindro de 3
# vertices = prisma triangular extruido). Pivote en el piso, en el
# centro del pedestal.

PEDESTAL_R = 0.10
PEDESTAL_H = 0.75
PRISM_RADIUS = 0.08
PRISM_LEN = 0.25

parts = []


def add_cyl(name, radius, depth, loc, target_list, rot=(0.0, 0.0, 0.0), vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=vertices)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    target_list.append(obj)
    return obj


add_cyl("Pedestal", PEDESTAL_R, PEDESTAL_H, (0.0, 0.0, PEDESTAL_H / 2.0), parts)

prism_z = PEDESTAL_H + PRISM_RADIUS * 0.6
add_cyl("Prism", PRISM_RADIUS, PRISM_LEN, (0.0, 0.0, prism_z), parts,
        rot=(1.5708, 0.0, 0.0), vertices=3)

bpy.ops.object.select_all(action='DESELECT')
for p in parts:
    p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()

mesh_obj = bpy.context.active_object
mesh_obj.name = "SM_PrismStand_Ciencias_A"
mesh_obj.data.name = "SM_PrismStand_Ciencias_A_Mesh"

bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.uv.smart_project(angle_limit=66.0, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')

mat_pedestal = bpy.data.materials.new(name="M_Metal_PrismPedestal")
mat_pedestal.use_nodes = True
bsdf_p = mat_pedestal.node_tree.nodes.get("Principled BSDF")
if bsdf_p:
    bsdf_p.inputs["Base Color"].default_value = (0.2, 0.2, 0.22, 1.0)
    bsdf_p.inputs["Roughness"].default_value = 0.4
    bsdf_p.inputs["Metallic"].default_value = 0.7

mat_glass = bpy.data.materials.new(name="M_Glass_Prism")
mat_glass.use_nodes = True
bsdf_g = mat_glass.node_tree.nodes.get("Principled BSDF")
if bsdf_g:
    bsdf_g.inputs["Base Color"].default_value = (0.85, 0.9, 0.95, 1.0)
    bsdf_g.inputs["Roughness"].default_value = 0.05
    if "Transmission Weight" in bsdf_g.inputs:
        bsdf_g.inputs["Transmission Weight"].default_value = 0.9
    bsdf_g.inputs["IOR"].default_value = 1.5

mesh_obj.data.materials.clear()
mesh_obj.data.materials.append(mat_pedestal)
mesh_obj.data.materials.append(mat_glass)

mesh = mesh_obj.data
pedestal_top_z = PEDESTAL_H - 0.001
for poly in mesh.polygons:
    coords = [mesh.vertices[v].co for v in poly.vertices]
    cz = sum(c.z for c in coords) / len(coords)
    if cz > pedestal_top_z:
        poly.material_index = 1

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, PEDESTAL_H / 2.0))
collision_obj = bpy.context.active_object
collision_obj.name = "UCX_SM_PrismStand_Ciencias_A_00"
collision_obj.scale = (PEDESTAL_R * 2.0, PEDESTAL_R * 2.0, PEDESTAL_H)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
collision_obj.display_type = 'WIRE'
collision_obj.hide_render = True

bpy.ops.wm.save_as_mainfile(
    filepath="C:\\Users\\jeffa\\Desktop\\Proyecto\\Modelos-3D\\Ciencias\\SM_PrismStand_Ciencias_A.blend")

print("RESULT_NAME:", mesh_obj.name)
print("RESULT_DIMS: X={:.3f} Y={:.3f} Z={:.3f}".format(*mesh_obj.dimensions))
