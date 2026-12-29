"""Blender side: light (EXR) and a point-sampled pass of triangle ids for each drawing, from a geo file and its moved vertices.
args: <geo.npz> <dir with v###.npz, passes written beside> <percent> <samples> <drawings a-b | a,b>"""
import sys, os, json, math, time
import numpy as np, bpy
from mathutils import Matrix
GEO, DIR, PCT, SPP, FR = sys.argv[sys.argv.index('--') + 1:][:5]; PCT, SPP = int(PCT), int(SPP); frames = [int(k) for k in FR.split(',')] if ',' in FR or '-' not in FR else list(range(int(FR.split('-')[0]), int(FR.split('-')[1]) + 1))
frames = [f for f in frames if not os.path.exists(f'{DIR}/ok{f:03d}') and os.path.exists(f'{DIR}/v{f:03d}.npz')]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
z = np.load(GEO); info = json.loads(str(z['info'])); V0, tri, sm = z['v'], z['tri'], z['smooth']; owner = z['obj'] - 1
mv = np.load(f'{DIR}/v{frames[0]:03d}.npz')['moving'] if frames else []
if not frames: print('# nothing to draw'); sys.exit()
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0], o.inputs[0])
a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'fid'; ov = nt.nodes.new('ShaderNodeOutputAOV'); ov.aov_name = 'fid'; nt.links.new(a.outputs['Fac'], ov.inputs['Value'])
starts = {int(a): int(b) for a, b in mv}; O = info['objects']; mov = np.array([q['v0'] in starts for q in O]); shadow = np.array([q['shadow'] for q in O]); slot = np.zeros(len(V0), int); k = 0
for (a_, b_) in mv: slot[a_:b_] = np.arange(k, k + b_ - a_); k += b_ - a_
meshes = []
for M in (False, True):
    for S in (True, False):
        pick = (mov == M) & (shadow == S); f = np.flatnonzero(pick[owner])
        if not len(f): continue
        vi, inv = np.unique(tri[f], return_inverse=True); me = bpy.data.meshes.new('g'); me.vertices.add(len(vi)); me.loops.add(len(f) * 3); me.polygons.add(len(f)); me.vertices.foreach_set('co', V0[vi].ravel()); me.loops.foreach_set('vertex_index', inv.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', sm[f])
        at = me.attributes.new('fid', 'FLOAT', 'FACE'); at.data.foreach_set('value', (f + 1).astype(np.float32)); me.materials.append(m); me.update(calc_edges=True); ob = bpy.data.objects.new('g', me); s.collection.objects.link(ob); ob.visible_shadow = S
        if M: meshes.append((me, slot[vi]))
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); s.collection.objects.link(cam); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 6000; cd.clip_start = .02; s.camera = cam; s.render.resolution_x, s.render.resolution_y = info['W'], info['H']
suns = []
for l in info['lights']:
    q = bpy.data.lights.new('sol', 'SUN'); q.energy = l['energy']; q.color = l['color']; q.angle = l['angle']; ob = bpy.data.objects.new('sol', q); s.collection.objects.link(ob); ob.matrix_world = Matrix(l['m']); suns.append(ob)
s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
c = s.cycles; c.device = 'GPU'; c.max_bounces = 0; c.use_adaptive_sampling = False; s.render.use_persistent_data = False; c.denoising_use_gpu = False
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
for n in w.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs[0].default_value = (0, 1, 0, 1); n.inputs[1].default_value = 1
s.view_settings.view_transform = 'Raw'; s.render.film_transparent = True; s.render.resolution_percentage = PCT; vl = s.view_layers[0]; x = vl.aovs.add(); x.name = 'fid'; x.type = 'VALUE'
im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.exr_codec = 'ZIP'; t00 = time.time()
for f in frames:
    t0 = time.time(); r = np.load(f'{DIR}/v{f:03d}.npz'); v = r['v']
    for me, sl in meshes: me.vertices.foreach_set('co', v[sl].ravel()); me.update()
    cam.matrix_world = Matrix(r['cam'].tolist()); cd.lens = float(r['lens'])
    if 'lights' in r:
        for ob, q in zip(suns, r['lights']): ob.matrix_world = Matrix(q.tolist())
    vl.use_pass_normal = vl.use_pass_position = False; c.samples = SPP; c.use_denoising = PCT >= 60; c.pixel_filter_type = 'BOX'; im.color_depth = '16'; s.render.filepath = f'{DIR}/l{f:03d}.exr'; bpy.ops.render.render(write_still=True)
    vl.use_pass_normal = vl.use_pass_position = True; c.samples = 1; c.use_denoising = False; c.pixel_filter_type = 'GAUSSIAN'; c.filter_width = .01; im.color_depth = '32'; s.render.filepath = f'{DIR}/d{f:03d}.exr'; bpy.ops.render.render(write_still=True)
    open(f'{DIR}/ok{f:03d}', 'w').close(); print(f'# {f} {time.time() - t0:.1f} s', flush=True)
    if time.time() - t00 > 540: print('# stopped, more to do'); break
