"""Render local 9:16 scene cards from voice kit outputs. No accounts or uploads."""
import argparse, json, os, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W,H=1080,1920
FPS=30

def font(size,bold=False):
    names = [Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/("arialbd.ttf" if bold else "arial.ttf"),
             Path("/usr/share/fonts/truetype/dejavu")/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]
    for p in names:
        if p.is_file(): return ImageFont.truetype(str(p),size)
    raise RuntimeError("Arial or DejaVu Sans font not found.")

def fit(draw,text,width,size,bold=False):
    while size>=26:
        f=font(size,bold)
        if draw.textlength(text,font=f)<=width: return f
        size-=2
    return font(26,bold)

def wrap(draw,text,f,width):
    lines=[]; line=""
    for w in text.split():
        n=(line+" "+w).strip()
        if line and draw.textlength(n,font=f)>width: lines.append(line);line=w
        else: line=n
    if line: lines.append(line)
    return lines

def card(path,heading,caption,index,total):
    img=Image.new("RGB",(W,H)); d=ImageDraw.Draw(img)
    for y in range(H):
        t=y/H
        d.line((0,y,W,y), fill=(int(10+10*t),int(24+19*t),int(45+21*t)))
    # Original graphical identity: editorial rings and accent lines
    for r in (210,300,390,480):
        d.ellipse((950-r,405-r,950+r,405+r),outline=(30,61,85),width=2)
    d.rounded_rectangle((87,140,993,226),radius=20,fill=(19,48,70),outline=(55,88,103),width=2)
    d.text((119,159),"EXAM HEADLINES",font=font(38,True),fill="#F5F8FA")
    d.rounded_rectangle((812,153,970,213),radius=15,fill="#F4C45C")
    d.text((891,183),"360",font=font(38,True),anchor="mm",fill="#0B182D")
    d.line((100,360,260,360),fill="#F4C45C",width=9)
    d.text((100,398),"YOUR DAILY STUDY BRIEF",font=font(35,True),fill="#F4C45C")
    fs=86
    while fs>44:
        f=font(fs,True); lines=wrap(d,heading,f,860)
        if len(lines)<=4: break
        fs-=2
    y=515
    for line in lines:
        d.text((100,y),line,font=f,fill="#FFFFFF")
        y+=fs+18
    d.rounded_rectangle((88,1050,992,1440),radius=36,fill="#142D46",outline="#365A72",width=3)
    f=font(50)
    lines=wrap(d,caption,f,790)
    while len(lines)>5 and f.size>30:
        f=font(f.size-2);lines=wrap(d,caption,f,790)
    y=1245-len(lines)*(f.size+16)/2
    for line in lines:
        d.text((135,y),line,font=f,fill="#E6EDF3"); y+=f.size+16
    for i in range(total):
        step=880/total
        x=int(100+i*step)
        d.rounded_rectangle((x,1535,int(x+step-12),1547),radius=5,fill="#F4C45C" if i<=index else "#37516B")
    d.text((100,1610),"UPSC  /  JUDICIARY  /  LAW",font=font(36,True),fill="#F4C45C")
    url="exam-headlines-360.pages.dev"
    d.text((100,1680),url,font=fit(d,url,870,40),fill="#D7E5EE")
    img.save(path)

def run(args):
    subprocess.run([str(x) for x in args],check=True)

def ffmpeg():
    if shutil.which("ffmpeg"): return shutil.which("ffmpeg")
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

def duration(ff,audio):
    import re
    p=subprocess.run([ff,"-hide_banner","-i",str(audio)],capture_output=True,text=True)
    m=re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)",p.stderr)
    if not m: raise RuntimeError(f"Could not read duration: {audio}")
    h,mn,s=map(float,m.groups()); return h*3600+mn*60+s

def render():
    p=argparse.ArgumentParser()
    p.add_argument("--audio-dir",type=Path,default=ROOT/"output")
    p.add_argument("--cards",type=Path,default=ROOT/"video_cards.json")
    p.add_argument("--out",type=Path,default=ROOT/"output"/"exam_headlines_short.mp4")
    p.add_argument("--combined",type=Path)
    p.add_argument("--boundaries",type=float,nargs="+",help="Explicit approximate internal split seconds for combined narration.")
    a=p.parse_args()
    cards=json.loads(a.cards.read_text(encoding="utf-8-sig"))
    if not 1<=len(cards)<=10: raise ValueError("Use 1–10 cards.")
    ff=ffmpeg()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        t=Path(td); clips=[]
        if a.combined:
            b=[0]+(a.boundaries or [])+[duration(ff,a.combined)]
            if len(b)!=len(cards)+1 or any(x>=y for x,y in zip(b,b[1:])): raise ValueError("Invalid combined audio boundaries.")
        for i,c in enumerate(cards):
            print(f"Rendering scene {i+1}/{len(cards)}",flush=True)
            png=t/f"card{i}.png"; clip=t/f"scene{i}.mp4"
            card(png,c["heading"],c["caption"],i,len(cards))
            if a.combined:
                audio=a.combined; start=b[i]; seconds=b[i+1]-start
            else:
                audio=a.audio_dir/f"scene_{i+1:02d}.wav"; start=0
                if not audio.is_file(): raise FileNotFoundError(f"Missing {audio}. Generate the voice first.")
                seconds=duration(ff,audio)
            frames=max(1,round(seconds*FPS)); seconds=frames/FPS
            # Oversample static slide before smooth subtle push-in; force uniform clip format.
            vf=f"scale=2160:3840,zoompan=z='min(1.035,1+on*0.035/{frames})':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={W}x{H}:fps={FPS}"
            run([ff,"-hide_banner","-loglevel","error","-y","-i",png,"-ss",str(start),"-i",audio,
                 "-vf",vf,"-af","apad","-map","0:v:0","-map","1:a:0","-t",str(seconds),
                 "-r",str(FPS),"-c:v","libx264","-preset","ultrafast","-crf","20","-pix_fmt","yuv420p",
                 "-c:a","aac","-ar","48000","-ac","2","-b:a","160k",clip])
            clips.append(clip)
        listing=t/"clips.txt";listing.write_text("".join(f"file '{x.name}'\n" for x in clips))
        run([ff,"-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",listing,
             "-c","copy","-movflags","+faststart",a.out])
    print("Saved:",a.out)
    print("Review audio and on-screen text before publishing.")

if __name__=="__main__": render()
