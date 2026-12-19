"""Local animated proof cards and optional picture inserts. Source audio is opt-in."""
import subprocess, os, math, re, json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg

FF=imageio_ffmpeg.get_ffmpeg_exe()
BASE=[FF,"-nostdin","-hide_banner","-loglevel","error","-xerror","-n"]
def run(*args):
    subprocess.run([*BASE,*map(str,args)],check=True)
def clean(source,out):
    run("-i",source,"-map","0:a:0","-af","highpass=f=70,afftdn=nr=6:nf=-45,loudnorm=I=-16:TP=-2:LRA=9","-ar",48000,"-c:a","pcm_s24le",out)
def face(b):
    for name in [b.get("font"),"segoeuib.ttf","DejaVuSans-Bold.ttf","/System/Library/Fonts/Supplemental/Arial Bold.ttf"]:
        if name:
            try:return ImageFont.truetype(name,36)
            except OSError:pass
    raise ValueError("Set brand.json font to a local bold TTF supporting your language")
def fitted(draw,font,text,width,size):
    words=text.split()
    if not words:raise ValueError("Empty card")
    for n in range(size,15,-2):
        f=font.font_variant(size=n)
        lines=[""]
        for w in words:
            line=(lines[-1]+" "+w).strip()
            if draw.textlength(line,font=f)>width:lines.append(w)
            else:lines[-1]=line
        if len(lines)<=2 and all(lines) and max(draw.textlength(s,font=f) for s in lines)<=width:return f,lines
    raise ValueError("Shorten this card: "+text)
def centered(d,xy,style,color):
    f,lines=style
    for i,line in enumerate(lines):
        d.text((xy[0],xy[1]+(i-(len(lines)-1)/2)*f.size*1.15),line,font=f,anchor="mm",fill=color)
def frames(project,ep,b,w,h):
    scale=w/540;fps=b["fps"];font=face(b)
    ink,paper,accent=(b[k] for k in ("ink","paper","accent"))
    for number,s in enumerate(ep["scenes"],1):
        count=round(float(s["seconds"])*fps)
        base=Image.new("RGB",(w,h),paper)
        d=ImageDraw.Draw(base)
        def rect(coords,color,r=0):
            d.rounded_rectangle(tuple(round(n*scale) for n in coords),radius=int(r*scale),fill=color)
        for x in range(0,w,int(18*scale)):
            for y in range(0,h,int(18*scale)):
                d.point((x,y),fill=ink)
        rect((0,0,540,184),ink)
        rect((42,83,56,109),accent)
        label=fitted(d,font,b["label"],300*scale,int(23*scale))
        centered(d,(222*scale,95*scale),label,paper)
        centered(d,(430*scale,95*scale),(font.font_variant(size=int(21*scale)),[f"{number:02}"]),accent)
        header=fitted(d,font,s["headline"],370*scale,int(62*scale))
        caption=fitted(d,font,s["caption"],365*scale,int(35*scale))
        rect((38,368,462,646),ink,22)
        rect((38,665,462,789),ink,20)
        centered(d,(250*scale,726*scale),caption,paper)
        src=None
        vw,vh=int(400*scale),int(254*scale)
        if s["visual"]:
            path=(project/s["visual"]).resolve(strict=True)
            if not path.is_file():raise ValueError(path)
            vf=f"fps={fps},scale={vw}:{vh}:force_original_aspect_ratio=decrease,pad={vw}:{vh}:(ow-iw)/2:(oh-ih)/2"
            src=subprocess.Popen([*BASE,"-ss",str(s["offset"]),"-i",str(path),"-an","-vf",vf,"-frames:v",str(count),"-f","rawvideo","-pix_fmt","rgb24","pipe:1"],stdout=subprocess.PIPE)
        try:
            for j in range(count):
                frame=base.copy();d=ImageDraw.Draw(frame)
                t=j/count
                shift=round(-22*(1-min(1,j/(fps*.25)))**3)
                rect((48+shift,164,462+shift,349),ink,19)
                rect((38+shift,154,452+shift,339),accent,19)
                centered(d,((245+shift)*scale,245*scale),header,ink)
                if src:
                    data=src.stdout.read(vw*vh*3)
                    if len(data)!=vw*vh*3:raise ValueError("Insert shorter than scene or invalid. Check offset.")
                    frame.paste(Image.frombytes("RGB",(vw,vh),data),(int(50*scale),int(380*scale)))
                elif s.get("bars"):
                    a,z=s["bars"]
                    if min(a,z)<0 or not max(a,z):raise ValueError("Expected two nonnegative counts")
                    for k,v in enumerate((a,z)):
                        y=428+99*k
                        centered(d,(112*scale,(y+22)*scale),fitted(d,font,str(v),99*scale,int(29*scale)),paper)
                        width=255*v/max(a,z)*(.3+.7*min(1,(j+1)/(fps*.45)))
                        if width:rect((177,y,177+width,y+44),paper if k==0 else accent,6)
                else:
                    for k in range(3):
                        radius=(28+34*k+8*math.sin(5*t+k))*scale
                        cx,cy=250*scale,506*scale
                        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=accent,width=int(5*scale))
                    centered(d,(250*scale,506*scale),(font.font_variant(size=int(28*scale)),[f"{number:02}"]),paper)
                rect((0,940,540*(number-1+(j+1)/count)/len(ep["scenes"]),960),ink)
                yield frame
            if src and src.wait():raise ValueError("Insert decode failed")
        finally:
            if src:
                src.stdout.close()
                if src.poll() is None:src.kill();src.wait()
def render(project,out,ep,b,duration,x):
    w,h=(540,960) if x.preview else (1080,1920)
    pictures=out/"picture.mp4"
    cmd=[*BASE,"-f","rawvideo","-s",f"{w}x{h}","-pix_fmt","rgb24","-r",str(b["fps"]),"-i","pipe:0","-an","-c:v","libx264","-threads","4","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",str(pictures)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for i,image in enumerate(frames(project,ep,b,w,h)):
                if not i:image.save(out/"first-frame.png")
                proc.stdin.write(image.tobytes())
        finally:proc.stdin.close()
        if proc.wait():raise ValueError("Picture encode failed")
    mux(pictures,out,x,duration)

def seconds(source,stream):
    log=subprocess.run([FF,"-hide_banner","-nostdin","-i",str(source),"-map",stream,"-f","null","-"],stderr=subprocess.PIPE,check=True).stderr
    times=re.findall(rb"time=(\d+):(\d+):([\d.]+)",log)
    if not times:raise ValueError("Cannot verify media duration")
    hr,mi,sec=map(float,times[-1])
    return hr*3600+mi*60+sec

def mux(pictures,out,x,duration):
    if duration is None:duration=seconds(pictures,"0:v:0")
    final=pictures
    if x.audio or x.fx:
        feeds=[];mix=[]
        for source,gain in ((x.audio,1),(x.fx,.20)):
            if not source:continue
            if seconds(source,"0:a:0")>duration+.02:raise ValueError("Audio exceeds edit. Retime scenes before export.")
            feeds.extend(["-i",source])
            i=len(mix)+1
            mix.append(f"[{i}:a:0]aresample=48000,volume={gain},apad[a{i}]")
        final=out/"mix.mp4"
        filters=";".join(mix)+";"+"".join(f"[a{i+1}]" for i in range(len(mix)))+f"amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.85:level=0:latency=1[a]"
        run("-i",pictures,*feeds,"-filter_complex",filters,"-map","0:v:0","-map","[a]","-t",duration,"-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",final)
    run("-i",final,"-map","0:v","-map","0:a?","-f","null","-")
    print("Decoded",final)
    return final

def effects(ep,fps,dest):
    """Short non-tonal paper swishes or clicks at explicitly marked cuts."""
    import wave,random,array,sys
    rng=random.Random(101)
    with wave.open(str(dest),"wb") as w:
        w.setparams((1,2,48000,0,"NONE",""))
        pos=frames=0
        for scene in ep["scenes"]:
            frames+=round(float(scene["seconds"])*fps)
            stop=round(48000*frames/fps)
            kind=scene.get("effect","")
            length=min(stop-pos,{"":0,"click":850,"paper":6900}[kind])
            samples=array.array("h")
            for j in range(length):
                env=math.exp(-j/170) if kind=="click" else math.sin(math.pi*j/length)**2
                samples.append(round(rng.uniform(-9000,9000)*env))
            if sys.byteorder!="little":samples.byteswap()
            w.writeframes(samples.tobytes())
            w.writeframes(bytes(2*(stop-pos-length)))
            pos=stop
