"""رندر shard من IR مع فشل صريح عند أي مشكلة."""
import sys, os, json, argparse, math, subprocess

# استخراج args بعد '--' فقط
script_args = []
if '--' in sys.argv:
    idx = sys.argv.index('--')
    script_args = sys.argv[idx+1:]
else:
    script_args = sys.argv[1:]

ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True)
ap.add_argument('--seed', default='0')
ap.add_argument('--audio-timings')
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--end', type=int)
ap.add_argument('--out', default='out/blender_frames')
a = ap.parse_args(script_args)

print(f"Python: {sys.executable}", flush=True)
print(f"sys.path: {sys.path[:3]}...", flush=True)

repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, repo)

try:
    from core.ir import load
    from core.style_dna import style_dna
    print("✅ تم استيراد core", flush=True)
except ImportError as e:
    print(f"❌ فشل استيراد core: {e}", file=sys.stderr)
    sys.exit(1)

try:
    from text.shape_arabic import shape
    print("✅ تم استيراد text.shape_arabic", flush=True)
except ImportError as e:
    print(f"❌ فشل استيراد text.shape_arabic: {e}", file=sys.stderr)
    print("تأكد من تثبيت uharfbuzz و fonttools في بيئة Blender", file=sys.stderr)
    sys.exit(1)

try:
    from render.blender.build_scene import (clear, hdri_studio, lights, camera, ground, setup_render)
    from render.blender.glyph_curves import glyph_object
    print("✅ تم استيراد render.blender", flush=True)
except ImportError as e:
    print(f"❌ فشل استيراد render.blender: {e}", file=sys.stderr)
    sys.exit(1)

import bpy
from mathutils import noise

print("="*60)
print("Blender render shard - start")
print("="*60)

sc = bpy.context.scene
ir = load(a.scene); dna = style_dna(a.seed)
timings = None
if a.audio_timings and os.path.exists(a.audio_timings):
    timings = json.load(open(a.audio_timings, encoding='utf-8'))

clear()
ground(); lights(); hdri_studio()

words = []
if timings and 'words' in timings:
    for w in timings['words']:
        sh = shape(w['text'], ir['font'])
        words.append({**w, **sh, 'size': 110 if len(w['text']) <= 8 else 82})
else:
    ct = 0.0
    for ph in ir['phrases']:
        for w in ph.split():
            sh = shape(w, ir['font'])
            words.append({'text': w, 'start': ct, 'end': ct+0.4, **sh,
                          'size': 110 if len(w) <= 8 else 82})
            ct += 0.4
        ct += 0.2

print(f"Words to render: {len(words)}")

group = bpy.data.collections.new('text_group'); bpy.context.scene.collection.children.link(group)
mat = bpy.data.materials.new('text_mat'); mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value = 0.25
bsdf.inputs['Metallic'].default_value = 0.6
fg = dna['palette']['fg']
rgb = [int(fg[i:i+2], 16)/255.0 for i in (1,3,5)]
bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)

scale = 0.0025
n_glyphs = 0
errors = []
for i, w in enumerate(words):
    for j, g in enumerate(w['glyphs']):
        if not g['contours']: continue
        try:
            obj = glyph_object(f'w{i}_g{j}', g['contours'])
            obj.location.x = -g['x'] * scale
            obj.location.y = 0.02
            obj.location.z = g['y'] * scale * 0.001
            obj.rotation_euler = (math.radians(90), 0, 0)
            obj.data.materials.append(mat)
            group.objects.link(obj)
            bpy.context.scene.collection.objects.unlink(obj)
            n_glyphs += 1
        except Exception as e:
            msg = f"فشل بناء الحرف {j} من الكلمة {i} ({w['text']}): {e}"
            print(f"⚠️ {msg}", file=sys.stderr)
            errors.append(msg)

print(f"✅ تم بناء {n_glyphs} حرف | أخطاء: {len(errors)}")

if n_glyphs == 0:
    print("❌ لا حروف للرندر — فشل البناء", file=sys.stderr)
    sys.exit(1)

target = bpy.data.objects.new('text_target', bpy.data.meshes.new('t'))
bpy.context.collection.objects.link(target)
target.location = (0, 0.02, 0.15)
cam = camera(dof_fstop=dna['dof_fstop'], target=target)

setup_render(sc, ir['fps'])

sc.frame_start = a.start
sc.frame_end = a.end - 1 if a.end else int(ir['duration']*ir['fps'])

os.makedirs(a.out, exist_ok=True)
sc.render.filepath = os.path.join(a.out, 'f_')

@bpy.app.handlers.persistent
def frame_change_pre(scene):
    t = scene.frame_current / scene.render.fps
    seed_int = dna['seed_int']
    drift = dna['camera_drift']
    dx = noise.noise([t*0.6 + seed_int*0.001, 0, 0]) * drift * 30
    dy = noise.noise([0, t*0.5 + seed_int*0.001, 0]) * drift * 20
    cam = bpy.data.objects.get('cam')
    if cam:
        cam.location.x = dx
        cam.location.z = 0.6 + dy
bpy.app.handlers.frame_change_pre.append(frame_change_pre)

print(f"بدء الرندر: frames {sc.frame_start}-{sc.frame_end} to {a.out}")
print(f"Render settings: {sc.render.engine}, samples={sc.cycles.samples}, device={sc.cycles.device}")

try:
    result = bpy.ops.render.render(animation=True)
    print(f"bpy.ops.render.render returned: {result}")
except Exception as e:
    print(f"❌ استثناء أثناء الرندر: {e}", file=sys.stderr)
    import traceback; traceback.print_exc()
    sys.exit(1)

frames = sorted([f for f in os.listdir(a.out) if f.startswith('f_') and f.endswith('.png')])
expected = sc.frame_end - sc.frame_start + 1

print(f"الإطارات المنتجة: {len(frames)} من أصل {expected}")

if len(frames) == 0:
    print(f"❌ فشل: لم يُنتج أي إطار في {a.out}", file=sys.stderr)
    print(f"محتويات المجلد: {os.listdir(a.out) if os.path.exists(a.out) else 'غير موجود'}", file=sys.stderr)
    sys.exit(1)

if len(frames) < expected:
    print(f"❌ فشل: أُنتجت {len(frames)} إطار من أصل {expected}", file=sys.stderr)
    print(f"أول 5 إطارات: {frames[:5]}", file=sys.stderr)
    print(f"آخر 5 إطارات: {frames[-5:]}", file=sys.stderr)
    sys.exit(1)

print(f"✅ نجح الرندر: {len(frames)} إطار")
print("="*60)
