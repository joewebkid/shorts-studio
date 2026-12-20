"""Private event store and offline cross-channel board. Browser actions belong to the operator."""
import argparse, datetime as dt, hashlib, json, os, re, sqlite3, tempfile
from pathlib import Path
from urllib.parse import urlsplit

HOME=Path(os.environ.get("SHORTS_HOME",Path.home()/".shorts-studio"))
SITES={
 "youtube":("YouTube Shorts","studio.youtube.com","youtube.com youtu.be"),
 "vk":("VK Клипы","vk.ru","vk.ru vk.com vkvideo.ru"),
 "rutube":("RUTUBE Shorts","studio.rutube.ru","rutube.ru"),
 "instagram":("Instagram Reels","www.instagram.com","instagram.com"),
 "tiktok":("TikTok","www.tiktok.com","tiktok.com"),
 "dzen":("Дзен","dzen.ru","dzen.ru"),
 "ok":("ОК Клипы","ok.ru","ok.ru"),
 "facebook":("Facebook Reels","www.facebook.com","facebook.com"),
 "telegram":("Telegram","web.telegram.org","telegram.org t.me")
}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def valid_url(site,url):
 u=urlsplit(url)
 if u.scheme!='https' or u.username or u.password or not any(u.hostname==d or (u.hostname or '').endswith('.'+d) for d in SITES[site][2].split()):
  raise ValueError('Unexpected URL for '+site)
def key(s):
 if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,79}',s):raise ValueError('Bad key')
 return s
def events(db):
 return [json.loads(row[0]) for row in db.execute('select body from events order by seq')]
def state(rows):
 accounts={};clips={};seen=set()
 for e in rows:
  kind=e['kind'];site=e.get('site')
  if kind=='account':
   if site not in SITES or e['state'] not in ('ready','login','verify','candidate','blocked','off'):raise ValueError('Bad account')
   if e['state']=='ready' and not e.get('identity'):raise ValueError('Missing identity')
   previous=accounts.get(site,{})
   if previous.get('state')=='ready' and e['state']=='ready' and previous.get('identity')!=e.get('identity'):
    raise ValueError('Verify the account change before replacing an active identity')
   valid_url(site,e['url']);accounts[site]=e
   continue
  cid=key(e['clip'])
  if kind=='clip':
   if cid in clips or not e['title'].strip():raise ValueError('Duplicate or unnamed clip')
   if e.get('file'):

    if not e.get('sha256'):raise ValueError('Missing hash')
    if e['sha256'] in seen:raise ValueError('Master already registered')
    seen.add(e['sha256'])
   clips[cid]={**e,'posts':{}}
   continue
  if kind=='master':
   if clips[cid].get('file') or e['sha256'] in seen:raise ValueError('Master already bound')
   clips[cid].update(file=e['file'],sha256=e['sha256']);seen.add(e['sha256'])
   continue
  p=clips[cid]['posts']
  if site not in accounts:raise ValueError('Register account first')
  if kind=='post':
   valid_url(site,e['url'])
   if site in p and p[site]['url']!=e['url'] and p[site]['state']!='failed':raise ValueError('Different URL already tracked')
   if e['state'] not in ('public','draft','processing','scheduled','failed','unknown'):raise ValueError('Bad delivery status')
   if any(x['posts'].get(site,{}).get('url')==e['url'] for k,x in clips.items() if k!=cid):raise ValueError('URL already tracked')
   p[site]={**e,'history':p.get(site,{}).get('history',[]),'comments':p.get(site,{}).get('comments',{})}
  elif kind=='sample':
   for field in ('views','likes','count'):
    val=e.get(field)
    if val is not None and (type(val)!=int or val<0):raise ValueError(field)
   if e.get('approx') and e.get('views') is not None:raise ValueError('Use one view measure')
   if not e.get('source'):raise ValueError('Missing measurement source')
   p[site]['history'].append(e)
  elif kind=='comment':
   if not e.get('id') or not e.get('text'):raise ValueError('Missing comment ID or text')
   if e.get('url'):valid_url(site,e['url'])
   p[site]['comments'][e['id']]=e
  else:raise ValueError('Unknown event')
 return dict(accounts=accounts,clips=clips)
def plan(data,cid,picks):
 clip=data['clips'][cid];result={}
 if not clip.get('file') or sha(clip['file'])!=clip['sha256']:raise ValueError('Missing or changed master')
 for site in picks:
  a=data['accounts'][site];p=clip['posts'].get(site)
  result[site]='skip: '+p['state'] if p else ('verify in Studio' if a['state']=='ready' else 'skip: '+a['state'])
 return result
def apply(db,batch):
 db.execute('create table if not exists events(seq integer primary key, body text unique)')
 with db:
  db.execute('begin immediate')
  old=events(db);new=[]
  for raw in batch:
   e=dict(raw);e.setdefault('at',dt.datetime.now().astimezone().isoformat(timespec='seconds'))
   if dt.datetime.fromisoformat(e['at']).tzinfo is None:raise ValueError('Include time zone')
   if e['kind'] in ('clip','master') and e.get('file'):
    e['file']=str(Path(e['file']).resolve());e['sha256']=sha(e['file'])
   if e not in old and e not in new:new.append(e)
  data=state(old+new)
  for e in new:db.execute('insert into events(body) values(?)',(json.dumps(e,ensure_ascii=False,sort_keys=True),))
 return data
def render(data,path):
 data['labels']={k:x[0] for k,x in SITES.items()}
 data['updated']=dt.datetime.now().astimezone().isoformat(timespec='minutes')
 tpl=Path(__file__).with_name('board.html').read_text('utf-8-sig')
 body=tpl.replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
 path.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as f:f.write(body)
 os.replace(f.name,path)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--channel',required=True,type=key);ap.add_argument('--import-json',type=Path)
 ap.add_argument('--export-json',type=Path)
 ap.add_argument('--out',type=Path);ap.add_argument('--plan');ap.add_argument('--sites',nargs='+')
 a=ap.parse_args();root=HOME/'channels'/a.channel;root.mkdir(exist_ok=True,parents=True)
 batch=json.loads(a.import_json.read_text('utf-8-sig')) if a.import_json else []
 with sqlite3.connect(root/'board.sqlite',timeout=15) as db:
  d=apply(db,batch)
  d['channel']=a.channel
  if a.export_json:a.export_json.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
  if a.plan:print(json.dumps(plan(d,a.plan,a.sites or list(d['accounts'])),ensure_ascii=False))
  target=a.out or root/'board.html';render(d,target);print(target)
if __name__=='__main__':main()
