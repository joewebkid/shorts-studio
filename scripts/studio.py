"""Versioned, offline Shorts workspace. No network or provider calls."""
import argparse, csv, hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path
from datetime import date

HOME=Path(os.environ.get("SHORTS_HOME",Path.home()/".shorts-studio"))
PY=HOME/"runtime-v1"/("Scripts/python.exe" if os.name=="nt" else "bin/python")
def read(p):
    return json.loads(p.read_text("utf-8-sig"))
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("x",encoding="utf-8") as f:
        f.write((json.dumps(x,ensure_ascii=False,indent=2) if not isinstance(x,str) else x)+"\n")
def revision(folder):
    folder.mkdir(parents=True,exist_ok=True)
    n=max([int(p.name[1:]) for p in folder.iterdir() if re.fullmatch(r"v\d+",p.name)]+[0])+1
    target=folder/f"v{n:02}"
    target.mkdir()
    return target
def channel(key):
    if not re.fullmatch("[a-z][a-z0-9_-]{0,40}",key):raise ValueError("Invalid channel key")
    return HOME/"channels"/key
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    return h.hexdigest()
def brand(b):
    for k in ("ink","paper","accent"):
        if not re.fullmatch("#[0-9a-fA-F]{6}",b[k]):raise ValueError(k)
    if b["fps"] not in (24,25,30,50,60):raise ValueError("fps")
    if len(set(b[k] for k in ("ink","paper","accent")))<3:raise ValueError("Use distinct colors")
    return b
def init(p,key,ru):
    c=channel(key)
    if not (c/"brand.json").exists():
        write(c/"brand.json",dict(label=key.upper(),ink="#142343",paper="#FFF7E4",accent="#FFD749",fps=25,font="",voice="",motion="",avoid=[],evidence="",cta=""))
    if not (c/"account.json").exists():
        write(c/"account.json",dict(handle="",channel_id="",studio_profile="",creative_profile="",script_model="",video_model="",require_browser=False))
    p.mkdir(parents=True,exist_ok=False)
    for d in ("source","voice","effects","exports","reviews"): (p/d).mkdir()
    write(p/".gitignore","*\n")
    write(p/"brand.json",brand(read(c/"brand.json")))
    rows=[("Где клики?", "Учебный пример"),("400 → 240","Минус 160 кликов"),("Что проверить?", "Сравните запросы")] if ru else [("Lost clicks?", "Sample data"),("400 → 240","160 fewer clicks"),("What changed?", "Check the queries")]
    write(p/"episode.json",dict(channel=key,language="ru" if ru else "en",title="",description="",sources=[],scenes=[
        dict(seconds=2,headline=h,caption=t,line=t,visual="",offset=0,evidence="",bars=[400,240]) for h,t in rows]))
    print(p,c)
def stamp(seconds):
    m,s=divmod(round(seconds*1000),60000)
    return f"{m//60:02}:{m%60:02}:{s//1000:02},{s%1000:03}"
def kit(p):
    ep=read(p/"episode.json")
    b=brand(read(p/"brand.json"))
    fps=b["fps"]
    if not ep["scenes"]:raise ValueError("Empty timeline")
    srt=[]; lines=[]; frames=0
    for i,s in enumerate(ep["scenes"],1):
        count=round(float(s["seconds"])*fps)
        if count<1 or float(s["offset"])<0:raise ValueError("Invalid timing")
        start=frames/fps
        frames+=count
        if not s["line"].strip():raise ValueError("Missing spoken line")
        srt.append(f"{i}\n{stamp(start)} --> {stamp(frames/fps)}\n{s['line']}\n")
        lines.append(f"<p><small>{stamp(start)} · {i}</small><br>{html.escape(s['line'])}</p>")
    out=revision(p/"exports")
    write(out/"episode.json",ep);write(out/"brand.json",b)
    write(out/"speech.srt","\n".join(srt))
    write(out/"prompter.html",'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<style>body{background:#10182b;color:white;max-width:22em;margin:28vh auto 90vh;font:clamp(28px,5vw,60px)/1.35 system-ui;padding:4vw}small{color:#ffda69;font-size:45%}</style>'''+''.join(lines)+'''<script>let n=0;onkeydown=e=>{if(['Space','ArrowUp','ArrowDown'].includes(e.code)){e.preventDefault();n=Math.max(0,Math.min(document.querySelectorAll('p').length-1,n+(e.code==='ArrowUp'?-1:1)));document.querySelectorAll('p')[n].scrollIntoView({block:'center',behavior:'smooth'})}}</script>''')
    write(out/"review.json",dict(channel=ep["channel"],seconds=frames/fps,approved=False,video_id=None,
        checks=["facts","rights","voice","first frame","phone safe area","subtitles","channel ID","audience","disclosure","visibility"]))
    print(out,flush=True)
    return out,ep,b,frames/fps
def stats(p,file):
    key=read(p/"episode.json")["channel"]
    cid=read(channel(key)/"account.json")["channel_id"]
    if not cid:raise ValueError("Set the verified channel_id first")
    with file.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    seen=set()
    if not rows:raise ValueError("No metrics")
    for r in rows:
        identity=(r["video_id"],r["start"],r["end"])
        if r["channel_id"]!=cid or not identity[0] or identity in seen:raise ValueError("Wrong channel, missing video or duplicate")
        seen.add(identity)
        if date.fromisoformat(r["start"])>date.fromisoformat(r["end"]):raise ValueError("Date range")
        for field in ("views","engaged_views","likes","comments"):
            if r.get(field) and int(r[field])<0:raise ValueError(field)
        v=r.get("views"); likes=r.get("likes")
        r["like_rate_pct"]=round(100*int(likes)/int(v),2) if likes and v and int(v)>0 else None
    target=revision(p/"analytics")/"metrics.json";write(target,rows);print(target)
def main():
    a=argparse.ArgumentParser()
    a.add_argument("action",choices=["init","kit","save-brand","render","clean","effects","remix","stats","doctor"])
    a.add_argument("project",type=Path)
    a.add_argument("--channel",default="default")
    a.add_argument("--ru",action="store_true")
    for n in ("audio","fx","csv","picture"):a.add_argument("--"+n,type=Path)
    a.add_argument("--preview",action="store_true")
    x=a.parse_args();p=x.project.resolve()
    if x.action=="init":return init(p,x.channel,x.ru)
    if x.action=="kit":return kit(p)
    c=channel(read(p/"episode.json")["channel"])
    if x.action=="doctor":
        print(c,read(c/"account.json").get("handle"),"runtime:",PY.exists())
        for n in ("local-browser","voice-director"):
            print(n,any((d/n/"SKILL.md").is_file() for d in [Path(__file__).resolve().parents[2],Path(os.environ.get("CODEX_HOME",Path.home()/".codex"))/"skills",Path.home()/".agents/skills"]))
        return
    if x.action=="save-brand":
        b=brand(read(p/"brand.json")); backup=revision(c/"history")
        shutil.copyfile(c/"brand.json",backup/"brand.json")
        write(backup/"next.json",b);os.replace(backup/"next.json",c/"brand.json");print(backup);return
    if x.action=="stats":
        if not x.csv:a.error("--csv required")
        return stats(p,x.csv)
    if PY.exists() and Path(sys.executable).absolute()!=PY.absolute():
        raise SystemExit(subprocess.call([str(PY),"-B","-X","utf8",__file__,*sys.argv[1:]]))
    from media import render,clean,effects,mux
    if x.action=="effects":
        dest=revision(p/"effects")/"fx.wav"
        effects(read(p/"episode.json"),read(p/"brand.json")["fps"],dest)
        print(dest);return
    if x.action=="remix":
        if not x.picture or not (x.audio or x.fx):a.error("--picture and --audio or --fx required")
        out=revision(p/"exports")
        final=mux(x.picture,out,x,None)
        write(out/"checksums.json",{"source":digest(x.picture),"mix":digest(final)})
        return
    if x.action=="clean":
        if not x.audio:a.error("--audio required")
        dest=revision(p/"voice")/"clean.wav";clean(x.audio,dest);print(dest);return
    out,ep,b,duration=kit(p)
    render(p,out,ep,b,duration,x)
    write(out/"checksums.json",{f.name:digest(f) for f in out.iterdir() if f.is_file()})
if __name__=="__main__":main()
