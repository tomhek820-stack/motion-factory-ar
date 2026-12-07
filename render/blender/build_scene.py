"""بناء مشهد Cycles كامل من IR + DNA."""
import bpy, math, os

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for col in list(bpy.data.collections): bpy.data.collections.remove(col)
    for obj in list(bpy.data.objects): bpy.data.objects.remove(obj)

def hdri_studio(key_angle=35):
    world = bpy.context.scene.world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    bg   = nt.nodes.new('ShaderNodeBackground')
    out  = nt.nodes.new('ShaderNodeOutputWorld')
    tex  = nt.nodes.new('ShaderNodeTexEnvironment')
    hdri_dir = os.environ.get('HDRI_DIR', 'assets/hdri')
    for name in ['studio_small_08_1k.hdr','photo_studio_01_1k.hdr','studio_small_03_1k.hdr']:
        p = os.path.join(hdri_dir, name)
        if os.path.exists(p):
            import bpy_extras.image_utils as imgu
            tex.image = bpy.data.images.load(p); break
    else:
        # fallback: إضاءة صناعية
        nt.nodes.remove(tex)
        grad = nt.nodes.new('ShaderNodeMixRGB')
        grad.blend_type = 'MIX'
        grad.inputs[0].default_value = 1.0
        grad.inputs[1].default_value = (0.02, 0.02, 0.04, 1)
        grad.inputs[2].default_value = (0.05, 0.05, 0.12, 1)
        nt.links.new(grad.outputs[0], bg.inputs[0])
        nt.links.new(bg.outputs[0], out.inputs[0])
        return
    nt.links.new(tex.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])

def lights():
    # Key light
    key_data = bpy.data.lights.new('key', 'AREA')
    key_data.energy = 1200; key_data.size = 4; key_data.shape = 'RECTANGLE'
    key_data.use_shadow = True
    key = bpy.data.objects.new('key', key_data)
    key.location = (4, -3, 3.5)
    key.rotation_euler = (math.radians(55), math.radians(15), math.radians(-45))
    bpy.context.collection.objects.link(key)
    # Rim light
    rim_data = bpy.data.lights.new('rim', 'AREA')
    rim_data.energy = 800; rim_data.size = 2
    rim = bpy.data.objects.new('rim', rim_data)
    rim.location = (-3, 2, 2); rim.rotation_euler = (math.radians(70), math.radians(-10), math.radians(120))
    bpy.context.collection.objects.link(rim)

def camera(aspect=9/16, dof_fstop=2.8, target=None):
    cam_data = bpy.data.cameras.new('cam')
    cam_data.lens = 50; cam_data.sensor_fit = 'HORIZONTAL'
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = dof_fstop
    cam_data.dof.focus_distance = 3.0
    cam = bpy.data.objects.new('cam', cam_data)
    cam.location = (0, -4.5, 0.6)
    cam.rotation_euler = (math.radians(85), 0, 0)
    if target:
        cam.data.dof.focus_object = target
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam

def ground():
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0,0,0))
    plane = bpy.context.active_object; plane.name = 'ground'
    mat = bpy.data.materials.new('ground_mat'); mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = 0.35
    bsdf.inputs['Metallic'].default_value = 0.1
    bsdf.inputs['Base Color'].default_value = (0.08, 0.08, 0.12, 1)
    plane.data.materials.append(mat)
    return plane

def setup_render(sc, fps=30):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    sc.cycles.max_bounces = 6
    sc.cycles.transmission_bounces = 4
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.render.fps = fps
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1920
    sc.render.resolution_percentage = 100
