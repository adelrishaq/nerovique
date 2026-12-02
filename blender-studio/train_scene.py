# Realistic stylised 3D world: steam train across a frozen lake at sunset.
# Run: blender -b -P train_scene.py -- --out <dir> [--engine EEVEE|CYCLES] [--res 1.0] [--frames a-b] [--shot build|clay|storm|swap] [--assets <dir>]
import bpy, math, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out', '//out'); ENGINE = arg('--engine', 'EEVEE'); RES = float(arg('--res', '1.0'))
FR = arg('--frames', '1-390'); SHOT = arg('--shot', 'build'); ASSETS = arg('--assets', '')
SAMPLES = int(arg('--samples', '64')); HERO_DIR = arg('--hero', '')
f0, f1 = [int(x) for x in FR.split('-')]
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x = int(1080 * RES); sc.render.resolution_y = int(1920 * RES)
sc.render.fps = 30; sc.frame_start = f0; sc.frame_end = f1
eng = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES
    try:
        sc.cycles.use_denoising = bool(bpy.app.build_options.openimagedenoise) if hasattr(bpy.app.build_options, 'openimagedenoise') else True
    except Exception: pass
    if '--nodenoise' in argv: sc.cycles.use_denoising = False
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
            try:
                prefs.compute_device_type = t; prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices: d.use = True
                    sc.cycles.device = 'GPU'; break
            except Exception: pass
    except Exception: pass
else:
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
    e = sc.eevee
    for k, v in (('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', True), ('use_gtao', True), ('use_bloom', True), ('shadow_ray_count', 2), ('use_volumetric_shadows', True)):
        try: setattr(e, k, v)
        except Exception: pass
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    try: sc.view_settings.view_transform = 'Filmic'
    except Exception: pass
sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False

CLAY = (SHOT == 'clay')

def setin(node, names, val):
    for n in names if isinstance(names, (list, tuple)) else [names]:
        if n in node.inputs:
            node.inputs[n].default_value = val; return

def mat(name, rgb, rough=0.7, metal=0.0, emit=None, emit_s=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = (0.72, 0.72, 0.72) if CLAY and not emit else rgb
    setin(b, 'Base Color', (*c, 1)); setin(b, 'Roughness', 0.6 if CLAY else rough); setin(b, 'Metallic', 0.0 if CLAY else metal)
    if coat and not CLAY: setin(b, ['Coat Weight', 'Clearcoat'], coat)
    if emit and not CLAY:
        setin(b, ['Emission Color', 'Emission'], (*emit, 1)); setin(b, 'Emission Strength', emit_s)
    return m

def obj_mat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def bevel(o, w=0.02, s=3):
    md = o.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = s; md.limit_method = 'ANGLE'

def cyl(r, d, loc, rot=(0, 0, 0), m=None, v=48, name='cyl'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = name; smooth(o)
    if m: obj_mat(o, m)
    return o

def box(size, loc, m=None, bv=0.02, name='box', rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size; o.name = name
    bpy.ops.object.transform_apply(scale=True)
    if bv: bevel(o, bv)
    if m: obj_mat(o, m)
    return o

def sph(r, loc, m=None, scale=(1, 1, 1), name='sph', seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.scale = scale; o.name = name; smooth(o)
    if m: obj_mat(o, m)
    return o

def parent(children, p):
    for c in children: c.parent = p; c.matrix_parent_inverse = p.matrix_world.inverted()

# ---------------- materials ----------------
M = {
 'black': mat('black', (0.015, 0.015, 0.018), 0.35, 0.6),
 'iron': mat('iron', (0.04, 0.04, 0.045), 0.45, 0.8),
 'red': mat('red', (0.55, 0.03, 0.02), 0.35, 0.1, coat=0.6),
 'brass': mat('brass', (0.9, 0.62, 0.22), 0.22, 1.0),
 'gold': mat('gold', (1.0, 0.72, 0.25), 0.25, 1.0),
 'wood': mat('wood', (0.25, 0.12, 0.05), 0.8),
 'glass': mat('glass', (1.0, 0.8, 0.45), 0.2, 0, emit=(1.0, 0.7, 0.35), emit_s=6.0),
 'lamp': mat('lamp', (1, 0.9, 0.7), 0.1, 0, emit=(1.0, 0.85, 0.6), emit_s=25.0),
 'coal': mat('coal', (0.02, 0.02, 0.02), 0.9),
 'snow': mat('snow', (0.92, 0.94, 0.98), 0.55),
 'pine': mat('pine', (0.05, 0.16, 0.11), 0.85),
 'bark': mat('bark', (0.12, 0.07, 0.04), 0.9),
 'rail': mat('rail', (0.35, 0.33, 0.32), 0.3, 1.0),
 'sleeper': mat('sleeper', (0.18, 0.11, 0.07), 0.9),
 'mount': mat('mount', (0.55, 0.52, 0.62), 0.9),
 'steam': mat('steam', (0.95, 0.93, 0.92), 1.0),
}
# ice: glossy bluish with noise roughness
ice = bpy.data.materials.new('ice'); ice.use_nodes = True
nt = ice.node_tree; b = nt.nodes['Principled BSDF']
if CLAY:
    setin(b, 'Base Color', (0.72, 0.72, 0.72, 1)); setin(b, 'Roughness', 0.6)
else:
    setin(b, 'Base Color', (0.55, 0.72, 0.85, 1)); setin(b, 'Roughness', 0.08); setin(b, ['Coat Weight', 'Clearcoat'], 1.0)
    tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 3.0; tex.inputs['Detail'].default_value = 8
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1); ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.45, 0.45, 0.45, 1)
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Roughness'])
    tex2 = nt.nodes.new('ShaderNodeTexVoronoi'); tex2.inputs['Scale'].default_value = 1.2
    try: tex2.feature = 'DISTANCE_TO_EDGE'
    except Exception: pass
    ramp2 = nt.nodes.new('ShaderNodeValToRGB'); ramp2.color_ramp.elements[0].position = 0.0; ramp2.color_ramp.elements[0].color = (0.95, 0.97, 1, 1); ramp2.color_ramp.elements[1].position = 0.03; ramp2.color_ramp.elements[1].color = (0.42, 0.62, 0.8, 1)
    nt.links.new(tex2.outputs['Distance'], ramp2.inputs['Fac']); nt.links.new(ramp2.outputs['Color'], b.inputs['Base Color'])
M['ice'] = ice

# ---------------- world / sky ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; bg = wn['Background']
hdr = None
if ASSETS and os.path.isdir(ASSETS):
    hs = sorted([f for f in os.listdir(ASSETS) if f.lower().endswith(('.hdr', '.exr'))])
    pick = [h for h in hs if ('storm' in h or 'cloud' in h)] if SHOT == 'storm' else [h for h in hs if 'storm' not in h]
    if pick: hdr = os.path.join(ASSETS, pick[0])
if hdr and not CLAY:
    env = wn.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(hdr)
    mp = wn.new('ShaderNodeMapping'); tc = wn.new('ShaderNodeTexCoord'); w.node_tree.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(arg('--hdr-rot', '200'))))
    w.node_tree.links.new(mp.outputs['Vector'], env.inputs['Vector']); w.node_tree.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
else:
    sky = wn.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(4 if SHOT != 'storm' else 2); sky.sun_rotation = math.radians(200)
        sky.air_density = 1.6 if SHOT != 'storm' else 6.0; sky.dust_density = 3.0 if SHOT != 'storm' else 8.0
    except Exception: pass
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.35 if not CLAY else 0.6
    if SHOT == 'storm' and not CLAY:
        mixn = wn.new('ShaderNodeMixRGB'); mixn.blend_type = 'MULTIPLY'; mixn.inputs['Fac'].default_value = 0.85
        mixn.inputs['Color2'].default_value = (0.35, 0.33, 0.45, 1)
        w.node_tree.links.new(sky.outputs['Color'], mixn.inputs['Color1']); w.node_tree.links.new(mixn.outputs['Color'], bg.inputs['Color'])
# sun
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(84), 0, math.radians(200)))
sun = bpy.context.object; sun.data.energy = 4.0 if SHOT != 'storm' else 1.2
sun.data.color = (1.0, 0.62, 0.38) if not CLAY else (1, 1, 1); sun.data.angle = math.radians(2)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(40), 0, math.radians(20)))
fill = bpy.context.object; fill.data.energy = 0.6; fill.data.color = (0.6, 0.7, 1.0)

# ---------------- terrain ----------------
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); lake = bpy.context.object; obj_mat(lake, M['ice']); lake.name = 'lake'
# snowy banks + mountains (displaced grids)
def displaced(size, loc, strength, scale, m, sub=7, name='terr', seed=1):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=2 ** sub, y_subdivisions=2 ** sub, size=size, location=loc)
    o = bpy.context.object; o.name = name
    t = bpy.data.textures.new(name + 't', 'CLOUDS'); t.noise_scale = scale; t.noise_depth = 4
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = strength; d.mid_level = 0.35
    smooth(o); obj_mat(o, m); return o
displaced(60, (0, -70, -0.6), 26, 9, M['mount'], name='mountains')
displaced(120, (0, -40, -0.9), 3.5, 3, M['snow'], name='bank_far')
displaced(30, (-24, 8, -0.4), 1.6, 2, M['snow'], name='bank_left')
# snow patches on ice
for i in range(40):
    x = random.uniform(-30, 30); y = random.uniform(-25, 12)
    if abs(y) < 2.2: continue
    p = sph(random.uniform(0.6, 2.2), (x, y, -0.05), M['snow'], scale=(1, random.uniform(0.4, 1), 0.06), seg=16)

# ---------------- pines ----------------
def pine(x, y, s=1.0):
    parts = [cyl(0.12 * s, 1.2 * s, (x, y, 0.6 * s), m=M['bark'], v=10)]
    for k in range(5):
        h = 1.0 * s + k * 0.75 * s; r = (1.5 - k * 0.26) * s
        bpy.ops.mesh.primitive_cone_add(radius1=r, depth=1.3 * s, location=(x, y, h), vertices=9)
        c = bpy.context.object; obj_mat(c, M['pine']); c.rotation_euler.z = random.random() * 6
        bpy.ops.mesh.primitive_cone_add(radius1=r * 0.82, depth=0.55 * s, location=(x, y, h + 0.36 * s), vertices=9)
        sn = bpy.context.object; obj_mat(sn, M['snow']); sn.rotation_euler.z = c.rotation_euler.z
        parts += [c, sn]
    return parts
PINES = []
for i in range(70):
    x = random.uniform(-45, 45); y = random.uniform(-38, -9)
    PINES.append((pine(x, y, random.uniform(0.8, 1.6)), (x, y)))
for i in range(14):
    x = random.uniform(-30, -12); y = random.uniform(4, 14)
    PINES.append((pine(x, y, random.uniform(0.8, 1.3)), (x, y)))

# ---------------- track ----------------
TRACK_Y = 0.0
for s in (-0.72, 0.72):
    box((260, 0.09, 0.14), (0, TRACK_Y + s, 0.27), M['rail'], bv=0.01, name='rail')
for i in range(-130, 131):
    box((0.28, 2.3, 0.14), (i * 1.0, TRACK_Y, 0.13), M['sleeper'], bv=0.01, name='sleeper')
# ballast-free snowy bed
box((260, 3.2, 0.12), (0, TRACK_Y, 0.03), M['snow'], bv=0.04, name='bed')

# ---------------- locomotive ----------------
def wheel(x, y, r, big=True):
    g = []
    t = cyl(r, 0.14, (x, y, r + 0.27), rot=(math.pi / 2, 0, 0), m=M['red'], v=64); g.append(t)
    tire = cyl(r * 1.04, 0.1, (x, y + (0.03 if y > 0 else -0.03), r + 0.27), rot=(math.pi / 2, 0, 0), m=M['iron'], v=64); g.append(tire)
    hub = cyl(r * 0.22, 0.2, (x, y + (0.04 if y > 0 else -0.04), r + 0.27), rot=(math.pi / 2, 0, 0), m=M['brass'], v=24); g.append(hub)
    n = 14 if big else 8
    for k in range(n):
        a = k / n * 2 * math.pi
        sp = box((0.05, 0.06, r * 0.82), (x + math.cos(a) * r * 0.45, y + (0.05 if y > 0 else -0.05), r + 0.27 + math.sin(a) * r * 0.45), M['iron'], bv=0, rot=(0, -a + math.pi / 2, 0)); g.append(sp)
    if big:
        cw = box((r * 0.7, 0.07, r * 0.32), (x, y + (0.06 if y > 0 else -0.06), r + 0.27 - r * 0.6), M['iron'], bv=0.02); g.append(cw)
    bpy.ops.object.empty_add(location=(x, y, r + 0.27)); e = bpy.context.object; parent(g, e)
    return e

def locomotive():
    parts = []; R = M['red']
    boiler = cyl(0.95, 6.2, (1.0, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['black'], v=64); parts.append(boiler)
    for bx in (-1.2, 0.0, 1.2, 2.4, 3.6):
        parts.append(cyl(0.975, 0.08, (bx, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['brass'], v=64))
    smk = cyl(1.0, 1.2, (4.65, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['iron'], v=64); parts.append(smk)
    door = cyl(0.8, 0.12, (5.3, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['iron'], v=48); parts.append(door)
    parts.append(sph(0.16, (5.38, 0, 2.35), M['brass']))
    # flared chimney
    bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.62, depth=1.5, location=(4.6, 0, 3.95), vertices=48); ch = bpy.context.object; smooth(ch); obj_mat(ch, M['black']); parts.append(ch)
    parts.append(cyl(0.66, 0.14, (4.6, 0, 4.75), m=M['brass'], v=48))
    parts.append(sph(0.42, (2.6, 0, 3.3), M['brass'], scale=(1, 1, 1.15)))   # steam dome
    parts.append(sph(0.36, (0.9, 0, 3.27), M['red'], scale=(1, 1, 1.1)))     # sand dome
    bell = sph(0.2, (1.8, 0, 3.45), M['gold'], scale=(1, 1, 1.3)); parts.append(bell)
    # headlamp
    parts.append(box((0.55, 0.55, 0.6), (5.1, 0, 3.55), M['black'], bv=0.06))
    lamp = cyl(0.2, 0.1, (5.4, 0, 3.55), rot=(0, math.pi / 2, 0), m=M['lamp'], v=32); parts.append(lamp)
    bpy.ops.object.light_add(type='SPOT', location=(5.5, 0, 3.55), rotation=(0, math.radians(90), 0)); sl = bpy.context.object; sl.data.energy = 600; sl.data.color = (1, 0.8, 0.5); sl.data.spot_size = math.radians(40); parts.append(sl)
    # frame / running board
    parts.append(box((7.6, 2.3, 0.28), (1.1, 0, 1.25), R, bv=0.04))
    parts.append(box((7.4, 2.5, 0.08), (1.1, 0, 1.45), M['black'], bv=0.02))
    # cab
    cab = box((2.0, 2.5, 2.3), (-2.95, 0, 2.6), R, bv=0.06); parts.append(cab)
    parts.append(box((2.5, 2.9, 0.18), (-2.95, 0, 3.82), M['black'], bv=0.06))
    for sgn in (-1, 1):
        parts.append(box((0.8, 0.06, 0.7), (-2.7, sgn * 1.26, 2.95), M['glass'], bv=0.02))
        parts.append(box((0.9, 0.08, 0.8), (-2.7, sgn * 1.28, 2.95), M['gold'], bv=0.0))
    parts.append(box((0.06, 1.6, 0.6), (-1.94, 0, 3.0), M['glass'], bv=0.0))
    # cowcatcher
    for k in range(9):
        yy = -1.0 + k * 0.25
        parts.append(box((1.2, 0.07, 0.07), (5.85, yy, 0.78), M['red'], bv=0, rot=(0, math.radians(38), 0)))
    parts.append(box((0.2, 2.3, 0.3), (5.4, 0, 1.15), M['black'], bv=0.03))
    # cylinders
    for sgn in (-1, 1):
        parts.append(cyl(0.42, 1.4, (3.9, sgn * 1.05, 1.2), rot=(0, math.pi / 2, 0), m=M['black'], v=40))
        parts.append(cyl(0.44, 0.08, (3.25, sgn * 1.05, 1.2), rot=(0, math.pi / 2, 0), m=M['brass'], v=40))
        parts.append(cyl(0.44, 0.08, (4.55, sgn * 1.05, 1.2), rot=(0, math.pi / 2, 0), m=M['brass'], v=40))
    # pipes / handrails
    for sgn in (-1, 1):
        parts.append(cyl(0.03, 5.6, (1.5, sgn * 1.0, 3.05), rot=(0, math.pi / 2, 0), m=M['brass'], v=10))
    bpy.ops.object.empty_add(location=(0, 0, 0)); root = bpy.context.object; root.name = 'loco'
    parent(parts, root)
    W = []
    for x in (2.4, 0.4, -1.6):
        for sgn in (-1, 1): W.append((wheel(x, sgn * 1.06, 0.82), 0.82))
    for x in (4.9,):
        for sgn in (-1, 1): W.append((wheel(x, sgn * 0.98, 0.42, big=False), 0.42))
    for e, r in W: e.parent = root
    # connecting rods (animated separately)
    rods = []
    for sgn in (-1, 1):
        rod = box((4.2, 0.07, 0.16), (0.4, sgn * 1.2, 1.09), M['iron'], bv=0.02, name='rod'); rod.parent = root; rods.append((rod, sgn))
    # tender
    tparts = [box((4.0, 2.5, 1.9), (-6.3, 0, 2.05), R, bv=0.06), box((3.6, 2.2, 0.4), (-6.3, 0, 3.05), M['coal'], bv=0.1),
              box((4.2, 2.6, 0.12), (-6.3, 0, 3.0), M['gold'], bv=0.0), box((4.4, 2.3, 0.3), (-6.3, 0, 1.0), M['black'], bv=0.03)]
    for k in range(18):
        tparts.append(sph(0.28, (-6.3 + random.uniform(-1.6, 1.6), random.uniform(-0.9, 0.9), 3.25), M['coal'], seg=8))
    for p in tparts: p.parent = root
    for x in (-5.2, -7.4):
        for sgn in (-1, 1):
            e = wheel(x, sgn * 1.0, 0.45, big=False); e.parent = root; W.append((e, 0.45))
    return root, W, rods

loco, WHEELS, RODS = locomotive()

# steam puffs
STEAM = []
for i in range(26):
    s = sph(0.6, (0, 0, -20), M['steam'], seg=16)
    d = s.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('st%d' % i, 'CLOUDS'); t.noise_scale = 0.35; d.texture = t; d.strength = 0.35
    s.modifiers.new('sub', 'SUBSURF').levels = 1
    STEAM.append(s)

# ---------------- delivery truck (swap shot) ----------------
TRUCK = None
if SHOT == 'swap':
    tp = [box((5.0, 2.4, 2.6), (-0.5, 0, 2.2), mat('tbox', (0.79, 0.45, 0.24), 0.6), bv=0.08),
          box((2.0, 2.3, 2.0), (3.1, 0, 1.9), M['red'], bv=0.12), box((0.06, 1.9, 0.9), (4.12, 0, 2.3), M['glass'], bv=0),
          box((7.2, 2.0, 0.3), (0.6, 0, 0.95), M['black'], bv=0.04)]
    bpy.ops.object.empty_add(location=(0, 0, 0)); TRUCK = bpy.context.object
    for p in tp: p.parent = TRUCK
    for x in (3.1, -0.4, -2.2):
        for sgn in (-1, 1):
            e = wheel(x, sgn * 1.1, 0.55, big=False); e.parent = TRUCK; WHEELS.append((e, 0.55))
    loco.hide_render = True
    for c in loco.children_recursive: c.hide_render = True

# ---------------- hero (2D character card) ----------------
HERO = None
if HERO_DIR and os.path.isdir(HERO_DIR):
    frames = sorted(f for f in os.listdir(HERO_DIR) if f.endswith('.png'))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.6, 1.55), rotation=(math.pi / 2, 0, 0))
    HERO = bpy.context.object; HERO.scale = (1.55, 3.1, 1)
    hm = bpy.data.materials.new('hero'); hm.use_nodes = True; hn = hm.node_tree
    for n in list(hn.nodes): hn.nodes.remove(n)
    img = bpy.data.images.load(os.path.join(HERO_DIR, frames[0])); img.source = 'SEQUENCE'
    it = hn.nodes.new('ShaderNodeTexImage'); it.image = img
    it.image_user.frame_duration = len(frames); it.image_user.use_auto_refresh = True; it.image_user.use_cyclic = True; it.image_user.frame_start = f0
    em = hn.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    tr = hn.nodes.new('ShaderNodeBsdfTransparent'); mx = hn.nodes.new('ShaderNodeMixShader'); out = hn.nodes.new('ShaderNodeOutputMaterial')
    hn.links.new(it.outputs['Color'], em.inputs['Color']); hn.links.new(it.outputs['Alpha'], mx.inputs['Fac'])
    hn.links.new(tr.outputs[0], mx.inputs[1]); hn.links.new(em.outputs[0], mx.inputs[2]); hn.links.new(mx.outputs[0], out.inputs['Surface'])
    try: hm.blend_method = 'HASHED'; hm.shadow_method = 'HASHED'
    except Exception: pass
    try: hm.surface_render_method = 'DITHERED'
    except Exception: pass
    HERO.data.materials.append(hm)
    # contact shadow blob
    bpy.ops.mesh.primitive_circle_add(radius=0.7, fill_type='NGON', location=(0, 2.6, 0.02)); blob = bpy.context.object
    bm = mat('blob', (0.05, 0.05, 0.08), 1.0); obj_mat(blob, bm); blob.scale = (1, 0.4, 1); blob.parent = HERO

# ---------------- camera ----------------
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 30
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6

# ---------------- animation (per frame handler: deterministic) ----------------
SPEED = 9.0  # m/s train speed
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def update(scene, *_):
    f = scene.frame_current; t = (f - 1) / 30.0
    x = -10 + SPEED * t
    body = TRUCK if TRUCK else loco
    body.location = (x, 0, 0); body.location.z = 0.03 * math.sin(t * 18)
    for e, r in WHEELS:
        e.rotation_euler = (0, SPEED * t / r, 0)
    for rod, sgn in RODS:
        a = SPEED * t / 0.82
        rod.location = (0.4 + 0.35 * math.cos(a), sgn * 1.2, 1.09 + 0.35 * math.sin(a))
    # steam: puffs born at chimney every 0.12 s, drift back and up
    for i, s in enumerate(STEAM):
        age = (t + i * 0.12) % (len(STEAM) * 0.12)
        cx = x + 4.6 - age * (SPEED * 0.85); s.location = (cx, random.Random(i).uniform(-0.3, 0.3) + age * 0.4, 4.9 + age * 1.6 + age * age * 0.3)
        sc_ = 0.4 + age * 1.1; s.scale = (sc_, sc_, sc_ * 0.85); s.hide_render = TRUCK is not None
    if HERO:
        hx = x + 2.0 - 1.2 * math.sin(t * 0.9)   # racing alongside, slightly ahead/behind
        HERO.location = (hx, 2.7, 1.55 + abs(math.sin(t * 9)) * 0.08)
    # camera: side tracking shot with slow push and drift
    cam.location = (x + 3.0 + 1.5 * math.sin(t * 0.4), 13.5 - 2.5 * ease(t / 6), 2.4 + 0.4 * math.sin(t * 0.3))
    target = Vector((x + 2.2, 0.6, 2.2))
    d = target - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.focus_distance = d.length

bpy.app.handlers.frame_change_pre.append(update)
sc.frame_set(f0)
os.makedirs(bpy.path.abspath(OUT), exist_ok=True)
sc.render.filepath = os.path.join(bpy.path.abspath(OUT), 'f_')
print('ENGINE', sc.render.engine, 'frames', f0, f1)
bpy.ops.render.render(animation=True)
