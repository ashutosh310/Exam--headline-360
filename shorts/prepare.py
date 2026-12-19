"""Validate one editorial draft and generate local per-scene narration."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
import argparse, json, math, re, subprocess, os
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"output"

def validate(d, allow_demo=False):
    if d.get("demo") is True:
        if not allow_demo: raise ValueError("Demo cannot be used as daily news.")
    elif d.get("date") != datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat():
        raise ValueError("No fresh editorial draft for today; no video produced.")
    if not 1<=len(d.get("sources",[]))<=5: raise ValueError("Source URLs required.")
    for url in d["sources"]:
        u=urlsplit(url)
        if u.scheme!="https" or not u.hostname or u.username or u.password: raise ValueError("Use HTTPS sources.")
    for key,maximum in (("title",100),("description",4000)):
        if not isinstance(d.get(key),str) or not 1<=len(d[key])<=maximum: raise ValueError("Invalid "+key)
    scenes=d.get("scenes",[])
    if not 3<=len(scenes)<=5: raise ValueError("Use 3–5 scenes.")
    for s in scenes:
        if s.get("language") not in ("en","hi"): raise ValueError("Invalid language")
        for key,maximum in (("text",240),("heading",64),("caption",125)):
            if not isinstance(s.get(key),str) or not 1<=len(s[key].strip())<=maximum: raise ValueError("Invalid scene "+key)
    if sum(len(s["text"].split()) for s in scenes)>135: raise ValueError("Narration too long.")
    return scenes

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--demo",action="store_true")
    p.add_argument("--validate-only",action="store_true")
    p.add_argument("--test-voice",action="store_true",help="Offline synthetic test only; not for publication.")
    a=p.parse_args()
    path=ROOT/("demo.json" if a.demo else "daily.json")
    d=json.loads(path.read_text(encoding="utf-8"))
    scenes=validate(d,a.demo)
    if a.validate_only: print("Valid editorial draft"); return
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("scene_*.wav"): f.unlink()
    (OUT/"cards.json").write_text(json.dumps([{"heading":s["heading"],"caption":s["caption"]} for s in scenes],ensure_ascii=False),encoding="utf-8")
    description=d["description"]+"\n\nSources:\n"+"\n".join(d["sources"])+"\n\nEducational information, not legal advice."
    if a.demo or a.test_voice: description="TEST DRAFT — NOT FOR PUBLICATION\n"+description
    (OUT/"metadata.json").write_text(json.dumps({"title":d["title"],"description":description,"date":d["date"],"demo":a.demo or a.test_voice,"synthetic_narration":True},ensure_ascii=False,indent=2),encoding="utf-8")
    if not a.test_voice:
        import torch, torchaudio
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(min(4,os.cpu_count() or 1))
        model=ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for i,s in enumerate(scenes,1):
        f=OUT/f"scene_{i:02d}.wav"
        if a.test_voice:
            subprocess.run(["espeak-ng","-v","hi" if s["language"]=="hi" else "en-in","-s","155","-w",str(f),s["text"]],check=True)
        else:
            with torch.inference_mode():
                wav=model.generate(s["text"],language_id=s["language"])
            wav=wav.detach().cpu().reshape(1,-1)
            if not torch.isfinite(wav).all() or wav.numel()<model.sr or wav.numel()>45*model.sr or float(wav.abs().max())<0.01:
                raise RuntimeError(f"Invalid narration scene {i}; stop for review.")
            torchaudio.save(str(f),wav,model.sr)
    print("Generated narration. Listen and review before publishing.")

if __name__=="__main__": main()
