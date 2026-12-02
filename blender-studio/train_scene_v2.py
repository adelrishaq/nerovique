# Nerovique "race" world: stylised-real steam train across a frozen lake at a lavender sunset.
# Plates only (the 2D character + overlays are composited later). Deterministic per frame.
# Run: blender -b -P train_scene_v2.py -- --out <dir> [--engine EEVEE|CYCLES] [--res 1.0]
#        [--frames a-b] [--look sunset|clay|storm] [--vehicle steam|bullet] [--build 1]
#        [--samples 64] [--nodenoise] [--assets <dir>] [--tb0 4.2 --tb1 6.0 --ttrain 2.5]
import bpy, math, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
OUT = arg('--out', '//out'); ENGINE = arg('--engine', 'EEVEE'); RES = float(arg('--res', '1.0'))
f0, f1 = [int(x) for x in arg('--frames', '1-450').split('-')]
LOOK = arg('--look', 'sunset'); VEH = arg('--vehicle', 'steam'); BUILD = arg('--build', '0') == '1'
SAMPLES = int(arg('--samples', '64')); ASSETS = arg('--assets', '')
TB0 = float(arg('--tb0', '4.2')); TB1 = float(arg('--tb1', '6.0')); TTRAIN = float(arg('--ttrain', '2.5'))
CLAY = LOOK == 'clay'; STORM = LOOK == 'storm'
R = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x = int(1080 * RES); sc.render.resolution_y = int(1920 * RES)
sc.render.fps = 30; sc.frame_start = f0; sc.frame_end = f1
engs = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
def tryset(o, k, v):
    try: setattr(o, k, v); return True
    except Exception: return False
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = '--nodenoise' not in argv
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
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engs else 'BLENDER_EEVEE'
    e = sc.eevee
    for k, v in (('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', True),
                 ('use_gtao', True), ('use_bloom', True), ('bloom_intensity', 0.04), ('shadow_ray_count', 2),
                 ('shadow_step_count', 8), ('use_soft_shadows', True), ('use_ssr', True), ('use_ssr_refraction', False),
                 ('volumetric_tile_size', '8'), ('use_volumetric_shadows', True)):
        tryset(e, k, v)
    try: e.ray_tracing_options.resolution_scale = '1'
    except Exception: pass
# motion blur (4.2+: render.use_motion_blur, older eevee.use_motion_blur)
tryset(sc.render, 'use_motion_blur', True); tryset(sc.eevee, 'use_motion_blur', True)
tryset(sc.render, 'motion_blur_shutter', 0.45); tryset(sc.eevee, 'motion_blur_shutter', 0.45)
if not tryset(sc.view_settings, 'view_transform', 'AgX'): tryset(sc.view_settings, 'view_transform', 'Filmic')
tryset(sc.view_settings, 'look', 'AgX - Base Contrast')
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'

# ---------------------------------------------------------------- helpers
def setin(node, names, val):
    for n in names if isinstance(names, (list, tuple)) else [names]:
        if n in node.inputs: node.inputs[n].default_value = val; return True
    return False

CLAYC = (0.78, 0.6, 0.44)
def mat(name, rgb, rough=0.6, metal=0.0, emit=None, emit_s=0.0, coat=0.0, keep=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    c = rgb if (keep or not CLAY) else CLAYC
    setin(b, 'Base Color', (*c, 1)); setin(b, 'Roughness', 0.62 if CLAY else rough)
    setin(b, 'Metallic', 0.0 if CLAY else metal)
    if coat and not CLAY: setin(b, ['Coat Weight', 'Clearcoat'], coat)
    if emit and (not CLAY or keep):
        setin(b, ['Emission Color', 'Emission'], (*emit, 1)); setin(b, 'Emission Strength', emit_s)
    return m

def assign(o, m):
    if o.type in ('MESH', 'CURVE'):
        o.data.materials.clear(); o.data.materials.append(m)
def smooth(o):
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
def bevel(o, w=0.02, s=3):
    md = o.modifiers.new('bv', 'BEVEL'); md.width = w; md.segments = s; md.limit_method = 'ANGLE'
def cyl(r, d, loc, rot=(0, 0, 0), m=None, v=48, name='cyl', r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=d, location=loc, rotation=rot, vertices=v)
    o = bpy.context.object; o.name = name; smooth(o)
    if m: assign(o, m)
    return o
def box(size, loc, m=None, bv=0.02, name='box', rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size; o.name = name
    bpy.ops.object.transform_apply(scale=True)
    if bv: bevel(o, bv)
    if m: assign(o, m)
    return o
def sph(r, loc, m=None, scale=(1, 1, 1), name='sph', seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.scale = scale; o.name = name; smooth(o)
    if m: assign(o, m)
    return o
def torus(R_, r, loc, rot=(math.pi / 2, 0, 0), m=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=12)
    o = bpy.context.object; smooth(o)
    if m: assign(o, m)
    return o
def empty(loc=(0, 0, 0), name='e'):
    bpy.ops.object.empty_add(location=loc); o = bpy.context.object; o.name = name; return o
def parent(children, p):
    for c in children:
        mw = c.matrix_world.copy(); c.parent = p; c.matrix_world = mw

def mix_rgb_node(nt):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; return n   # inputs: 0 fac, 6 A, 7 B ; output 2
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------------------------------------------------------------- palette per look
if STORM:
    SKY_TOP, SKY_HOR, SUN_COL, SUN_E = (0.05, 0.06, 0.09), (0.32, 0.33, 0.4), (0.75, 0.8, 1.0), 0.9
    ICE_COL = (0.3, 0.32, 0.42)
elif CLAY:
    SKY_TOP, SKY_HOR, SUN_COL, SUN_E = (0.5, 0.36, 0.3), (1.0, 0.78, 0.6), (1.0, 0.8, 0.62), 4.0
    ICE_COL = CLAYC
else:
    SKY_TOP, SKY_HOR, SUN_COL, SUN_E = (0.32, 0.24, 0.72), (1.0, 0.62, 0.66), (1.0, 0.72, 0.6), 3.6
    ICE_COL = (0.6, 0.58, 0.82)
VOID = (0.86, 0.85, 0.84)   # blank-set colour before the world builds

M = {
 'black': mat('black', (0.012, 0.012, 0.016), 0.36, 0.5, coat=0.15),
 'iron': mat('iron', (0.05, 0.05, 0.055), 0.4, 0.85),
 'steel': mat('steel', (0.55, 0.55, 0.58), 0.25, 1.0),
 'red': mat('red', (0.5, 0.025, 0.02), 0.32, 0.05, coat=0.7),
 'brass': mat('brass', (0.95, 0.66, 0.25), 0.2, 1.0),
 'gold': mat('gold', (1.0, 0.74, 0.28), 0.18, 1.0),
 'glass': mat('glass', (1.0, 0.8, 0.45), 0.15, 0, emit=(1.0, 0.72, 0.38), emit_s=4.0),
 'lamp': mat('lamp', (1, 0.8, 0.4), 0.1, 0, emit=(1.0, 0.7, 0.3), emit_s=10.0, keep=False),
 'coal': mat('coal', (0.02, 0.02, 0.02), 0.85),
 'snow': mat('snow', (0.9, 0.9, 0.97) if not STORM else (0.62, 0.64, 0.72), 0.5),
 'pine': mat('pine', (0.04, 0.13, 0.12) if not STORM else (0.03, 0.06, 0.07), 0.85),
 'bark': mat('bark', (0.12, 0.07, 0.05), 0.9),
 'rail': mat('rail', (0.45, 0.43, 0.45), 0.28, 1.0),
 'sleeper': mat('sleeper', (0.2, 0.12, 0.08), 0.9),
 'mount': mat('mount', (0.62, 0.56, 0.78) if not STORM else (0.25, 0.26, 0.32), 0.9),
 'rock': mat('rock', (0.22, 0.2, 0.26), 0.8),
 'navy': mat('navy', (0.02, 0.04, 0.12), 0.25, 0.3, coat=1.0),
 'white': mat('white', (0.85, 0.86, 0.9), 0.3, 0.0, coat=0.8),
 'dglass': mat('dglass', (0.01, 0.015, 0.03), 0.05, 0.4, coat=1.0),
 'hlamp': mat('hlamp', (1, 1, 1), 0.1, 0, emit=(1.0, 0.95, 0.85), emit_s=40.0),
}
# snow texture from assets on snow material (PC has Poly Haven snow_02)
def find_files(root, *keys):
    out = []
    if root and os.path.isdir(root):
        for dp, dn, fn in os.walk(root):
            for f in fn:
                lf = f.lower()
                if all(k in lf for k in keys): out.append(os.path.join(dp, f))
    return sorted(out)
snow_nor = [p for p in find_files(ASSETS, 'snow', 'nor') if p.lower().endswith(('.png', '.jpg', '.exr'))]
if snow_nor:
    nt = M['snow'].node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.3, 0.3, 0.3)
    it = nt.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(snow_nor[0]); it.image.colorspace_settings.name = 'Non-Color'
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.8
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], it.inputs['Vector'])
    nt.links.new(it.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
# sparkle-free subsurface feel for snow
setin(M['snow'].node_tree.nodes['Principled BSDF'], ['Subsurface Weight', 'Subsurface'], 0.15 if not CLAY else 0.0)

# ice: reflective with scrolling crack + frost pattern (gives speed cues); build fac mixes from void
ice = bpy.data.materials.new('ice'); ice.use_nodes = True; nt = ice.node_tree; b = nt.nodes['Principled BSDF']
setin(b, 'Roughness', 0.1 if not CLAY else 0.55); setin(b, ['Coat Weight', 'Clearcoat'], 0.0 if CLAY else 0.8)
tc = nt.nodes.new('ShaderNodeTexCoord')
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 0.35
tryset(vor, 'feature', 'DISTANCE_TO_EDGE')
nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.025
nt.links.new(vor.outputs['Distance'], cr.inputs['Fac'])
noi = nt.nodes.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = 0.25; noi.inputs['Detail'].default_value = 6
nt.links.new(tc.outputs['Object'], noi.inputs['Vector'])
frost = nt.nodes.new('ShaderNodeValToRGB'); frost.color_ramp.elements[0].position = 0.5; frost.color_ramp.elements[1].position = 0.7
frost.color_ramp.elements[0].color = (0, 0, 0, 1); frost.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(noi.outputs['Fac'], frost.inputs['Fac'])
base_ice = mix_rgb_node(nt); base_ice.inputs[6].default_value = (*ICE_COL, 1)
base_ice.inputs[7].default_value = ((0.92, 0.92, 0.98, 1) if not STORM else (0.55, 0.57, 0.66, 1)) if not CLAY else (*CLAYC, 1)
nt.links.new(frost.outputs['Color'], base_ice.inputs[0])
crack = mix_rgb_node(nt); crack.inputs[7].default_value = (0.95, 0.95, 1.0, 1) if not CLAY else (*CLAYC, 1)
nt.links.new(cr.outputs['Color'], crack.inputs[0]); nt.links.new(base_ice.outputs[2], crack.inputs[6])
# invert ramp: edge (0) -> crack colour
cr.color_ramp.elements[0].color = (1, 1, 1, 1); cr.color_ramp.elements[1].color = (0, 0, 0, 1)
ice_build = mix_rgb_node(nt); ice_build.inputs[6].default_value = (*VOID, 1)
nt.links.new(crack.outputs[2], ice_build.inputs[7]); nt.links.new(ice_build.outputs[2], b.inputs['Base Color'])
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.05; rr.inputs['To Max'].default_value = 0.35
nt.links.new(frost.outputs['Color'], rr.inputs['Value'])
if not CLAY: nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
M['ice'] = ice

# ---------------------------------------------------------------- world (gradient sky + sun glow + clouds)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wt = w.node_tree; bg = wt.nodes['Background']
SUN_DIR = Vector((-0.55, -0.83, 0.07)).normalized()   # low sun behind the train, slightly left
tcw = wt.nodes.new('ShaderNodeTexCoord')
sep = wt.nodes.new('ShaderNodeSeparateXYZ'); wt.links.new(tcw.outputs['Generated'], sep.inputs[0])
grad = wt.nodes.new('ShaderNodeValToRGB'); g = grad.color_ramp.elements
g[0].position = 0.0; g[0].color = (*SKY_HOR, 1); g[1].position = 0.45; g[1].color = (*SKY_TOP, 1)
mid = grad.color_ramp.elements.new(0.12); mid.color = tuple(0.5 * a + 0.5 * c for a, c in zip(SKY_HOR, SKY_TOP)) + (1,)
mr = wt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 1.0
wt.links.new(sep.outputs['Z'], mr.inputs['Value']); wt.links.new(mr.outputs['Result'], grad.inputs['Fac'])
dot = wt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = SUN_DIR
wt.links.new(tcw.outputs['Generated'], dot.inputs[0])
pw = wt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 6.0 if not STORM else 2.0
mx0 = wt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; mx0.inputs[1].default_value = 0.0
wt.links.new(dot.outputs['Value'], mx0.inputs[0]); wt.links.new(mx0.outputs[0], pw.inputs[0])
glow = mix_rgb_node(wt); glow.blend_type = 'ADD'
glow.inputs[7].default_value = ((1.0, 0.85, 0.7, 1) if not STORM else (0.15, 0.16, 0.2, 1))
wt.links.new(pw.outputs[0], glow.inputs[0]); wt.links.new(grad.outputs['Color'], glow.inputs[6])
# clouds (soft streaks; heavy in storm)
cn = wt.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 2.2 if not STORM else 1.6; cn.inputs['Detail'].default_value = 8
cmp = wt.nodes.new('ShaderNodeMapping'); cmp.inputs['Scale'].default_value = (1.0, 1.0, 4.0 if not STORM else 2.5)
wt.links.new(tcw.outputs['Generated'], cmp.inputs['Vector']); wt.links.new(cmp.outputs['Vector'], cn.inputs['Vector'])
cramp = wt.nodes.new('ShaderNodeValToRGB'); ce = cramp.color_ramp.elements
ce[0].position = 0.5 if not STORM else 0.35; ce[0].color = (0, 0, 0, 1); ce[1].position = 0.72 if not STORM else 0.62; ce[1].color = (1, 1, 1, 1)
wt.links.new(cn.outputs['Fac'], cramp.inputs['Fac'])
hmask = wt.nodes.new('ShaderNodeMapRange'); hmask.inputs['From Min'].default_value = 0.02; hmask.inputs['From Max'].default_value = 0.25
wt.links.new(sep.outputs['Z'], hmask.inputs['Value'])
cm = wt.nodes.new('ShaderNodeMath'); cm.operation = 'MULTIPLY'
wt.links.new(cramp.outputs['Color'], cm.inputs[0]); wt.links.new(hmask.outputs['Result'], cm.inputs[1])
cmul = wt.nodes.new('ShaderNodeMath'); cmul.operation = 'MULTIPLY'; cmul.inputs[1].default_value = 0.55 if not STORM else 0.9
wt.links.new(cm.outputs[0], cmul.inputs[0])
clouds = mix_rgb_node(wt)
clouds.inputs[7].default_value = ((1.0, 0.8, 0.85, 1) if not STORM else (0.1, 0.11, 0.14, 1)) if not CLAY else (1.0, 0.85, 0.7, 1)
wt.links.new(cmul.outputs[0], clouds.inputs[0]); wt.links.new(glow.outputs[2], clouds.inputs[6])
sky_build = mix_rgb_node(wt); sky_build.inputs[6].default_value = (*VOID, 1)
wt.links.new(clouds.outputs[2], sky_build.inputs[7]); wt.links.new(sky_build.outputs[2], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.35 if not STORM else 0.9

bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object
sun.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()
# sun from behind/side; add a key from camera side for readable faces
sun.data.energy = SUN_E; sun.data.color = SUN_COL; sun.data.angle = math.radians(3)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(160))); key = bpy.context.object
key.data.energy = 3.4 if not STORM else 1.0; key.data.color = (1.0, 0.82, 0.78) if not STORM else (0.7, 0.75, 0.9)
key.data.angle = math.radians(8)

# ---------------------------------------------------------------- terrain
SPEED = 9.0; X0 = -10.0; XLEN = 260
bpy.ops.mesh.primitive_plane_add(size=1, location=(XLEN / 2 - 40, 0, 0)); lake = bpy.context.object
lake.scale = (XLEN + 120, 300, 1); assign(lake, M['ice'])

def displaced(sx, sy, loc, strength, scale, m, sub=7, name='terr', mid_level=0.35, kind='CLOUDS'):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=2 ** sub, y_subdivisions=2 ** (sub - 2), size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = (sx, sy, 1); bpy.ops.object.transform_apply(scale=True)
    t = bpy.data.textures.new(name + 't', kind); t.noise_scale = scale; tryset(t, 'noise_depth', 4)
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = strength; d.mid_level = mid_level
    tryset(d, 'texture_coords', 'GLOBAL')
    smooth(o); assign(o, m); return o
TERRAIN = []
TERRAIN.append(displaced(XLEN + 200, 60, (XLEN / 2 - 40, -130, -3), 60, 30, M['mount'], name='mountains'))
TERRAIN.append(displaced(XLEN + 200, 36, (XLEN / 2 - 40, -34, -0.9), 3.0, 4, M['snow'], name='bank_far'))
# snow drifts on the ice near camera (speed cues) + a few rocks
DRIFTS = []
for i in range(70):
    x = R.uniform(-30, XLEN - 40); y = R.uniform(-14, -3)
    d = sph(R.uniform(0.5, 1.6), (x, y, -0.07), M['snow'], scale=(1.6, R.uniform(0.25, 0.5), 0.05), seg=20); DRIFTS.append(d)
rock_proto = None
rk = [p for p in find_files(ASSETS, 'boulder', '.blend')] + find_files(ASSETS, 'rock', '.blend')
ROCKS = []
for i in range(26):
    x = R.uniform(-30, XLEN - 40); y = R.uniform(-24, -12)
    r = sph(R.uniform(0.6, 1.6), (x, y, 0.1), M['rock'], scale=(1.2, 1, 0.7), seg=12)
    md = r.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('rk', 'VORONOI'); t.noise_scale = 0.6; md.texture = t; md.strength = 0.35
    cap = sph(1.0, (x, y, 0.1 + r.scale.z * 0.55), M['snow'], scale=(r.scale.x * 1.05, r.scale.y * 1.05, 0.25), seg=12)
    ROCKS += [r, cap]

# ---------------------------------------------------------------- snowy pines (instanced collection variants)
def make_pine(name, tiers=6, s=1.0, seed=0):
    rr = random.Random(seed); col = bpy.data.collections.new(name); parts = []
    parts.append(cyl(0.14 * s, 1.4 * s, (0, 0, 0.7 * s), m=M['bark'], v=10))
    for k in range(tiers):
        h = 1.1 * s + k * 0.78 * s; r = (1.75 - k * (1.45 / tiers)) * s
        c = cyl(r, 1.25 * s, (0, 0, h), m=M['pine'], v=11, r2=0.02); c.rotation_euler.z = rr.random() * 6
        md = c.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('pn', 'CLOUDS'); t.noise_scale = 0.5; md.texture = t; md.strength = 0.18 * s
        sn = cyl(r * 0.86, 0.5 * s, (0, 0, h + 0.33 * s), m=M['snow'], v=11, r2=0.02); sn.rotation_euler.z = c.rotation_euler.z
        md2 = sn.modifiers.new('d', 'DISPLACE'); md2.texture = t; md2.strength = 0.12 * s
        parts += [c, sn]
    for p in parts:
        for cc in p.users_collection: cc.objects.unlink(p)
        col.objects.link(p)
    return col
PINE_COLS = [make_pine('pineA', 6, 1.0, 1), make_pine('pineB', 7, 1.15, 2), make_pine('pineC', 5, 0.85, 3)]
TREES = []   # (empty, base_scale, delay)
def place_tree(x, y, s):
    bpy.ops.object.collection_instance_add(collection=PINE_COLS[R.randrange(3)].name, location=(x, y, 0))
    o = bpy.context.object; o.rotation_euler.z = R.random() * 6.28; o.scale = (s, s, s * R.uniform(0.9, 1.2))
    TREES.append((o, s, R.uniform(0, 0.55)))
for i in range(650):
    x = R.uniform(-40, XLEN - 20); y = -R.uniform(16, 48) - abs(R.gauss(0, 4))
    place_tree(x, y, R.uniform(0.6, 1.1) * (1 + (-y - 16) / 50))
for i in range(40):   # a few close foreground trees on a near bank, far left/right in the run
    x = R.uniform(-30, XLEN - 40); y = R.uniform(16, 24)
    place_tree(x, y, R.uniform(1.0, 1.5))
SNOWBANK_NEAR = displaced(XLEN + 200, 14, (XLEN / 2 - 40, 22, -0.6), 2.2, 3, M['snow'], name='bank_near')
TERRAIN.append(SNOWBANK_NEAR)

# ---------------------------------------------------------------- track (arrays, cheap)
TRACK = []
for sgn in (-0.72, 0.72):
    TRACK.append(box((XLEN + 120, 0.09, 0.14), (XLEN / 2 - 40, sgn, 0.27), M['rail'], bv=0.01, name='rail'))
sl = box((0.28, 2.3, 0.14), (-100, 0, 0.13), M['sleeper'], bv=0.01, name='sleeper')
am = sl.modifiers.new('arr', 'ARRAY'); am.count = int(XLEN + 120); am.relative_offset_displace = (1.0 / 0.28, 0, 0)
TRACK.append(sl)
TRACK.append(box((XLEN + 120, 3.0, 0.12), (XLEN / 2 - 40, 0, 0.03), M['snow'], bv=0.05, name='bed'))

# ---------------------------------------------------------------- steam locomotive
def wheel(x, y, r, spokes=12, red=True):
    g = []; side = 1 if y > 0 else -1; c = M['red'] if red else M['iron']
    g.append(torus(r * 0.9, r * 0.09, (x, y, r + 0.27), m=c))
    g.append(torus(r * 1.0, r * 0.06, (x, y - side * 0.02, r + 0.27), m=M['steel']))
    g.append(cyl(r * 0.24, 0.18, (x, y + side * 0.03, r + 0.27), rot=(math.pi / 2, 0, 0), m=c, v=24))
    g.append(cyl(r * 0.12, 0.24, (x, y + side * 0.05, r + 0.27), rot=(math.pi / 2, 0, 0), m=M['gold'], v=16))
    for k in range(spokes):
        a = k / spokes * 2 * math.pi
        g.append(box((0.055, 0.06, r * 0.72), (x + math.cos(a) * r * 0.5, y, r + 0.27 + math.sin(a) * r * 0.5), c, bv=0, rot=(0, -a + math.pi / 2, 0)))
    e = empty((x, y, r + 0.27), 'wheel'); parent(g, e); return e

def steam_loco():
    P = []
    P.append(cyl(0.95, 6.0, (1.1, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['black'], v=64))
    for bx in (-1.4, -0.2, 1.0, 2.2, 3.4):
        P.append(cyl(0.972, 0.09, (bx, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['gold'], v=64))
    P.append(cyl(1.02, 1.1, (4.6, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['black'], v=64))
    P.append(cyl(1.04, 0.08, (4.08, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['gold'], v=64))
    P.append(cyl(0.86, 0.14, (5.2, 0, 2.35), rot=(0, math.pi / 2, 0), m=M['iron'], v=48))
    P.append(sph(0.14, (5.3, 0, 2.35), M['gold']))
    # chimney: tapered stack with big flared crown
    P.append(cyl(0.34, 1.0, (4.6, 0, 3.75), m=M['black'], v=40))
    P.append(cyl(0.36, 0.9, (4.6, 0, 4.6), m=M['black'], v=40, r2=0.7))
    P.append(torus(0.7, 0.06, (4.6, 0, 5.05), rot=(0, 0, 0), m=M['gold']))
    P.append(cyl(0.4, 0.12, (4.6, 0, 3.3), m=M['gold'], v=40))
    # domes (big gold steam dome, red sand dome) + bell + whistle
    P.append(sph(0.5, (2.4, 0, 3.25), M['gold'], scale=(1, 1, 1.25)))
    P.append(cyl(0.5, 0.3, (2.4, 0, 3.15), m=M['gold'], v=40))
    P.append(sph(0.4, (0.4, 0, 3.22), M['gold'], scale=(1, 1, 1.2)))
    P.append(cyl(0.4, 0.3, (0.4, 0, 3.12), m=M['gold'], v=40))
    P.append(sph(0.26, (1.45, 0, 3.55), M['gold'], scale=(1, 1, 1.25)))
    P.append(cyl(0.05, 0.4, (1.45, 0, 3.25), m=M['gold'], v=10))
    P.append(cyl(0.07, 0.5, (-0.9, 0, 3.6), m=M['brass'], v=12))
    # lantern headlamp (box with glowing glass + gold frame)
    P.append(box((0.7, 0.62, 0.62), (5.0, 0, 3.6), M['black'], bv=0.05))
    P.append(box((0.08, 0.5, 0.5), (5.37, 0, 3.6), M['lamp'], bv=0.0))
    P.append(box((0.1, 0.62, 0.62), (5.36, 0, 3.6), M['gold'], bv=0.02))
    P.append(cyl(0.18, 0.3, (5.0, 0, 4.05), m=M['black'], v=16, r2=0.08))
    for sgn in (-1, 1): P.append(box((0.5, 0.06, 0.4), (5.0, sgn * 0.33, 3.6), M['lamp'], bv=0))
    bpy.ops.object.light_add(type='POINT', location=(5.6, 0, 3.6)); pl = bpy.context.object; pl.data.energy = 220; pl.data.color = (1, 0.75, 0.45)
    tryset(pl.data, 'shadow_soft_size', 0.3); P.append(pl)
    # running board, frame, buffer beam
    P.append(box((7.6, 2.3, 0.3), (1.2, 0, 1.25), M['red'], bv=0.04))
    P.append(box((7.4, 2.55, 0.08), (1.2, 0, 1.45), M['black'], bv=0.02))
    P.append(box((0.3, 2.6, 0.45), (5.35, 0, 1.2), M['red'], bv=0.05))
    # cab
    P.append(box((2.1, 2.55, 2.35), (-2.95, 0, 2.6), M['black'], bv=0.06))
    P.append(box((2.6, 2.95, 0.2), (-2.95, 0, 3.86), M['black'], bv=0.08))
    P.append(box((2.15, 2.6, 0.1), (-2.95, 0, 1.5), M['gold'], bv=0.0))
    for sgn in (-1, 1):
        P.append(box((0.85, 0.06, 0.75), (-2.75, sgn * 1.28, 2.95), M['glass'], bv=0.02))
        P.append(box((1.0, 0.07, 0.9), (-2.75, sgn * 1.27, 2.95), M['gold'], bv=0.0))
    P.append(box((0.06, 1.7, 0.6), (-1.88, 0, 3.0), M['glass'], bv=0.0))
    # cowcatcher: fan of red slats forming a wedge
    for k in range(11):
        yy = -1.1 + k * 0.22; reach = 1.25 - abs(yy) * 0.45
        P.append(box((reach, 0.07, 0.08), (5.45 + reach * 0.4, yy, 0.72), M['red'], bv=0, rot=(0, math.radians(36), math.radians(-yy * 18))))
    P.append(box((0.1, 2.4, 0.12), (5.5, 0, 1.0), M['red'], bv=0.02))
    # cylinders + steam chest
    for sgn in (-1, 1):
        P.append(cyl(0.44, 1.5, (3.95, sgn * 1.08, 1.25), rot=(0, math.pi / 2, 0), m=M['black'], v=40))
        for xx in (3.22, 4.68): P.append(cyl(0.46, 0.08, (xx, sgn * 1.08, 1.25), rot=(0, math.pi / 2, 0), m=M['gold'], v=40))
    root = empty((0, 0, 0), 'loco'); parent(P, root)
    W = []
    for x in (2.6, 0.5, -1.6):
        for sgn in (-1, 1): W.append((wheel(x, sgn * 1.08, 0.85, 14), 0.85))
    for x in (4.75,):
        for sgn in (-1, 1): W.append((wheel(x, sgn * 1.0, 0.42, 8), 0.42))
    for e_, r in W: e_.parent = root
    rods = []
    for sgn in (-1, 1):
        rod = box((4.4, 0.07, 0.17), (0.5, sgn * 1.24, 1.1), M['steel'], bv=0.02, name='rod'); rod.parent = root; rods.append((rod, sgn))
        pis = box((1.6, 0.06, 0.12), (3.5, sgn * 1.24, 1.25), M['steel'], bv=0.02, name='piston'); pis.parent = root; rods.append((pis, sgn * 10))
    # tender
    T = [box((4.0, 2.5, 1.9), (-6.3, 0, 2.05), M['black'], bv=0.06), box((3.6, 2.2, 0.35), (-6.3, 0, 3.05), M['coal'], bv=0.1),
         box((4.1, 2.6, 0.1), (-6.3, 0, 3.0), M['gold'], bv=0.0), box((4.4, 2.3, 0.3), (-6.3, 0, 1.0), M['red'], bv=0.03),
         box((4.05, 2.56, 0.08), (-6.3, 0, 1.6), M['gold'], bv=0.0)]
    for k in range(22):
        T.append(sph(0.26, (-6.3 + R.uniform(-1.6, 1.6), R.uniform(-0.9, 0.9), 3.22), M['coal'], seg=8))
    for p in T: p.parent = root
    for x in (-5.2, -7.4):
        for sgn in (-1, 1):
            e_ = wheel(x, sgn * 1.0, 0.48, 8); e_.parent = root; W.append((e_, 0.48))
    return root, W, rods

def bullet_train():
    P = []
    P.append(cyl(1.45, 18, (-5.0, 0, 2.3), rot=(0, math.pi / 2, 0), m=M['navy'], v=64))
    P.append(sph(1.45, (4.0, 0, 2.3), M['navy'], scale=(4.0, 1.0, 1.0), seg=64))
    P.append(cyl(1.47, 18, (-5.0, 0, 1.55), rot=(0, math.pi / 2, 0), m=M['white'], v=64)); P[-1].scale = (1, 1, 1); P[-1].scale = (1.0, 1.0, 1.0)
    w1 = P[-1]; w1.scale = (0.55, 1.0, 1.0)   # local x of rotated cylinder = world z
    w2 = sph(1.47, (3.9, 0, 1.55), M['white'], scale=(4.0, 1.0, 0.55), seg=64); P.append(w2)
    for sgn in (-1, 1):
        P.append(box((22.5, 0.04, 0.09), (-1.5, sgn * 1.43, 1.95), M['gold'], bv=0))
        P.append(box((15.5, 0.05, 0.55), (-5.5, sgn * 1.37, 2.75), M['dglass'], bv=0.2))
    P.append(sph(1.0, (6.0, 0, 2.95), M['dglass'], scale=(1.9, 0.92, 0.5), seg=48))
    for sgn in (-1, 1): P.append(sph(0.2, (8.6, sgn * 0.55, 1.85), M['hlamp'], scale=(1.6, 1, 0.6), seg=16))
    P.append(box((24, 2.3, 0.45), (-3.0, 0, 0.62), M['iron'], bv=0.08))
    root = empty((0, 0, 0), 'bullet'); parent(P, root)
    W = []
    for x in (5.5, 3.8, -11.0, -12.7):
        for sgn in (-1, 1):
            e_ = wheel(x, sgn * 1.0, 0.42, 6, red=False); e_.parent = root; W.append((e_, 0.42))
    return root, W, []

if VEH == 'bullet': BODY, WHEELS, RODS = bullet_train()
else: BODY, WHEELS, RODS = steam_loco()

# ---------------------------------------------------------------- steam (volumetric puffs)
smat = bpy.data.materials.new('steam'); smat.use_nodes = True; st = smat.node_tree
for n in list(st.nodes): st.nodes.remove(n)
vol = st.nodes.new('ShaderNodeVolumePrincipled'); out = st.nodes.new('ShaderNodeOutputMaterial')
setin(vol, 'Color', (1, 0.95, 0.95, 1) if not STORM else (0.7, 0.72, 0.78, 1))
setin(vol, 'Absorption Color', (0.9, 0.88, 0.9, 1)); setin(vol, 'Anisotropy', 0.35)
setin(vol, ['Emission Color'], (1.0, 0.85, 0.85, 1)); setin(vol, 'Emission Strength', 0.0)
em_mul = st.nodes.new('ShaderNodeMath'); em_mul.operation = 'MULTIPLY'; em_mul.inputs[1].default_value = 2.5 if not STORM else 0.6
nz = st.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 4
grd = st.nodes.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'
tco = st.nodes.new('ShaderNodeTexCoord'); st.links.new(tco.outputs['Object'], grd.inputs['Vector']); st.links.new(tco.outputs['Object'], nz.inputs['Vector'])
mul = st.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
st.links.new(grd.outputs['Fac'], mul.inputs[0]); st.links.new(nz.outputs['Fac'], mul.inputs[1])
dens = st.nodes.new('ShaderNodeMath'); dens.operation = 'MULTIPLY'; dens.inputs[1].default_value = 2.5
st.links.new(mul.outputs[0], dens.inputs[0]); st.links.new(dens.outputs[0], vol.inputs['Density'])
st.links.new(mul.outputs[0], em_mul.inputs[0]); st.links.new(em_mul.outputs[0], vol.inputs['Emission Strength'])
st.links.new(vol.outputs[0], out.inputs['Volume'])
STEAM = []
if VEH == 'steam':
    for i in range(22):
        bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, -30)); s = bpy.context.object; assign(s, smat); STEAM.append(s)

# ---------------------------------------------------------------- falling snow (storm)
FLAKES = []
if STORM:
    fm = mat('flake', (1, 1, 1), 0.5, emit=(0.9, 0.92, 1.0), emit_s=0.6, keep=True)
    for i in range(380):
        f_ = sph(R.uniform(0.02, 0.05), (0, 0, 0), fm, seg=6); FLAKES.append((f_, R.random(), R.random(), R.random()))

# ---------------------------------------------------------------- camera
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 30
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.2 if not CLAY else 1.8
tryset(cam.data, 'sensor_fit', 'VERTICAL'); cam.data.sensor_height = 36 * 16 / 9 / 1.0 if False else 36

# ---------------------------------------------------------------- per-frame state
TERRAIN_Z = {o.name: o.location.z for o in TERRAIN}
def update(scene, *_):
    f = scene.frame_current + getattr(scene, 'frame_subframe', 0.0); t = (f - 1) / 30.0
    x = X0 + SPEED * t
    # build: train pops in at TTRAIN, world fades/grows TB0..TB1
    if BUILD:
        tp = (t - TTRAIN) / 0.45; bt = (t - TB0) / max(0.01, TB1 - TB0)
    else:
        tp = 9; bt = 9
    s_tr = back(tp) if tp < 1 else 1.0
    BODY.location = (x + (-3.2 if VEH == 'bullet' else 0), 0, 0.025 * math.sin(t * 17) * (0.3 if VEH == 'bullet' else 1)); BODY.scale = (max(s_tr, 0.001),) * 3
    BODY.hide_render = tp <= 0
    for e_, r in WHEELS: e_.rotation_euler = (0, SPEED * t / r, 0)
    a = SPEED * t / 0.85
    for rod, sgn in RODS:
        # box() bakes its position into the mesh, so these are offsets from rest
        if abs(sgn) > 5:   # piston slides
            rod.location = (0.35 * math.cos(a), 0, 0)
        else:
            rod.location = (0.38 * math.cos(a), 0, 0.38 * math.sin(a))
    sky_f = ease(bt); sky_build.inputs[0].default_value = sky_f
    ice_build.inputs[0].default_value = ease(bt * 1.3)
    for o in TERRAIN:
        k = ease(bt * 1.2 - 0.1); o.scale.z = max(k, 0.001); o.hide_render = k <= 0
    for o in DRIFTS + ROCKS: o.hide_render = bt < 0.25
    for o in TRACK: o.hide_render = BUILD and tp <= 0
    for o, s, dl in TREES:
        k = back((bt - dl) / 0.35) if bt < 9 else 1.0
        o.scale = (s * max(k, 0.001),) * 3; o.hide_render = k <= 0.002
    # steam: puffs from chimney, stretched back by the wind
    n = len(STEAM)
    for i, s in enumerate(STEAM):
        age = (t + i * 0.11) % (n * 0.11)
        sz = (0.35 + age * 0.75) * (1 if tp > 0.5 else 0.001)
        s.location = (x + 4.6 - age * SPEED * 0.8 + R.random() * 0.01, 0.2 * math.sin(i * 1.7) + age * 0.25, 5.2 + age * 1.3 + age * age * 0.35)
        s.scale = (sz * 1.3, sz, sz * 0.85); s.rotation_euler = (i, i * 0.7, i * 1.3 + age)
    for f_, u, v, ww in FLAKES:
        fall = (t * (1.2 + v) + u * 7) % 7
        f_.location = (x + 3 + (u - 0.5) * 14 - fall * 1.5, 1 + ww * 9, 7 - fall)
    # camera: low tracking shot from the ice, train in the upper half, slight handheld drift
    cx = x + 2.6 + 0.35 * math.sin(t * 0.7)
    cam.location = (cx, 11.5 + 0.2 * math.sin(t * 0.37), 1.7 + 0.06 * math.sin(t * 1.3))
    tgt = Vector((cx + 0.2, 0.0, 0.9))
    d = tgt - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.focus_distance = (Vector((x + 2.6, 2.0, 1.5)) - cam.location).length

bpy.app.handlers.frame_change_pre.append(update)
sc.frame_set(f0)
os.makedirs(bpy.path.abspath(OUT), exist_ok=True)
sc.render.filepath = os.path.join(bpy.path.abspath(OUT), 'f_')
print('ENGINE', sc.render.engine, 'look', LOOK, 'veh', VEH, 'frames', f0, f1)
if '--stills' in argv:
    for fr in [int(v) for v in arg('--stills').split(',')]:
        sc.frame_set(fr); sc.render.filepath = os.path.join(bpy.path.abspath(OUT), 's_%04d.png' % fr)
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
