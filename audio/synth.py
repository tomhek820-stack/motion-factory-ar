"""توليد لكل عبارة → مدة كل WAV حقيقية = توقيت مضبوط بالبناء (لا تخمين)."""
import subprocess, wave, json
from pathlib import Path

def synth(phrases, piper_bin, model, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    master = outdir/"voice.wav"; params=None; all_frames=[]; words=[]; t=0.0
    for i,ph in enumerate(phrases):
        f = outdir/f"p{i}.wav"
        subprocess.run([piper_bin,"--model",model,"--output_file",str(f),
                        "--length_scale","1.0","--noise_scale","0.5","--noise_w","0.7",
                        "--sentence_silence","0.0"], input=ph.encode("utf-8"), check=True)
        with wave.open(str(f),"rb") as w:
            params = w.getparams(); n = w.getnframes(); sr = w.getframerate()
            data = w.readframes(n)
        dur = n/float(sr)
        ws = ph.split(); total = sum(len(x) for x in ws) or 1
        ct = t
        for wd in ws:
            share = dur*len(wd)/total
            words.append({"text":wd,"start":round(ct,4),"end":round(ct+share,4),
                          "source":"estimated_within_phrase"})
            ct += share
        all_frames.append(data)
        pad = int(sr*0.22)
        all_frames.append(b"\x00"*(pad*params.sampwidth*params.nchannels))
        t += dur + 0.22
    with wave.open(str(master),"wb") as out:
        out.setparams(params)
        for d in all_frames: out.writeframes(d)
    meta = {"duration":round(t,4),"words":words,
            "timing_source":"phrase_exact_word_estimated"}
    json.dump(meta, open(outdir/"timings.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    return meta
