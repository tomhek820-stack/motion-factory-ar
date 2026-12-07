import sys, os, json, math, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.ir import load
from core.style_dna import style_dna
from core.diversity import signature, novel_enough, Ledger
from text.shape_arabic import shape
from render.layout import place, assert_no_overlap
from render.svg_scene import frame
import cairosvg

ap = argparse.ArgumentParser()
ap.add_argument("--scene", default="scenes/demo.json")
ap.add_argument("--seed", default="20261207")
ap.add_argument("--out", default="out")
a = ap.parse_args()

ir = load(a.scene); dna = style_dna(a.seed)
led = Ledger(); sig = signature(ir, dna)
print("novel:", novel_enough(sig, led.last()))

fps = ir["fps"]; out = a.out
os.makedirs(f"{out}/frames", exist_ok=True); os.makedirs(f"{out}/final", exist_ok=True)

piper, model = "./piper/piper", "models/ar.onnx"
if os.path.exists(piper) and os.path.exists(model):
    from audio.synth import synth
    meta = synth(ir["phrases"], piper, model, out); print("✅ صوت حقيقي مُولّد")
else:
    meta = {"duration": ir["duration"], "words": [], "timing_source": "scripted_no_audio"}
    ct = 0.5
    for ph in ir["phrases"]:
        for w in ph.split():
            meta["words"].append({"text": w, "start": ct, "end": ct+0.35, "source": "scripted"}); ct += 0.4
        ct += 0.5
    meta["duration"] = ct
    print("⚠️ لا يوجد Piper — توقيت مكتوب، بلا صوت")

duration = meta["duration"] + 1.0

lines = []; idx = 0
for ph in ir["phrases"]:
    n = len(ph.split())
    grp = meta["words"][idx:idx+n]; idx += n
    if grp: lines.append([{**w, **shape(w["text"], ir["font"])} for w in grp])

words = place(lines)
assert_no_overlap(words)
print(f"أسطر: {len(lines)} | كلمات: {len(words)} | تخطيط RTL سليم")

n = int(math.ceil(duration*fps))
print(f"إطارات: {n} | مدة: {duration:.2f}s | عائلة: {dna['family']}")
for k in range(n):
    svg = frame(k/fps, words, dna, duration)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{out}/frames/f_{k:05d}.png",
                     output_width=1080, output_height=1920)
    if k % 60 == 0: print(f"  إطار {k}/{n}")

cmd = ["ffmpeg","-y","-framerate",str(fps),"-i",f"{out}/frames/f_%05d.png"]
has_audio = os.path.exists(f"{out}/voice.wav")
if has_audio: cmd += ["-i", f"{out}/voice.wav"]
cmd += ["-vf","format=yuv420p","-c:v","libx264","-preset","medium","-crf","19",
        "-profile:v","high","-movflags","+faststart"]
if has_audio: cmd += ["-c:a","aac","-b:a","192k","-ar","48000","-shortest"]
cmd += [f"{out}/final/9x16.mp4"]
subprocess.run(cmd, check=True)

led.add(sig)
json.dump({"dna":dna,"timing_source":meta["timing_source"],"duration":duration,
           "frames":n,"words":len(words),"lines":len(lines),"audio":has_audio,
           "layout":[{"text":w["text"],"tx":round(w["tx"],1),"y":w["y"],"start":w["start"]} for w in words]},
          open(f"{out}/report.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("✅ تم:", f"{out}/final/9x16.mp4")
