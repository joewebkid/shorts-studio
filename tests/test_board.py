import sys,json,tempfile,sqlite3,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import board as b
class Board(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
  self.p=Path(tmp.name)/'video.mp4';self.p.write_bytes(b'clip')
  self.db=sqlite3.connect(':memory:');self.addCleanup(self.db.close)
  self.rows=[dict(kind='account',site='youtube',identity='demo',url='https://studio.youtube.com/',state='ready'),dict(kind='clip',clip='demo',title='Clip',file=str(self.p))]
  self.post=dict(kind='post',site='youtube',clip='demo',url='https://youtube.com/shorts/x',state='public')
 def test_plan(self):
  d=b.apply(self.db,self.rows)
  self.assertEqual(b.plan(d,'demo',['youtube'])['youtube'],'verify in Studio')
  d=b.apply(self.db,[self.post])
  self.assertEqual(b.plan(d,'demo',['youtube'])['youtube'],'skip: public')
  self.p.write_bytes(b'changed')
  d=b.apply(self.db,[])
  with self.assertRaises(ValueError):b.plan(d,'demo',['youtube'])
 def test_rollback(self):
  b.apply(self.db,self.rows)
  with self.assertRaises(ValueError):b.apply(self.db,[self.post,{**self.post,'url':'https://evil.example/'}])
  self.assertEqual(len(b.events(self.db)),2)
 def test_comments(self):
  sample=dict(kind='sample',site='youtube',clip='demo',count=0,source='studio',views=None)
  comment=dict(kind='comment',site='youtube',clip='demo',id='one',text='</script><img src=x>')
  d=b.apply(self.db,self.rows+[self.post,sample,comment,comment])
  p=d['clips']['demo']['posts']['youtube']
  self.assertEqual(len(p['comments']),1);self.assertIsNone(p['history'][0]['views']);self.assertEqual(p['history'][0]['count'],0)
  dest=self.p.with_suffix('.html');b.render(d,dest)
  self.assertNotIn(comment['text'],dest.read_text('utf8'))
 def test_dupe(self):
  b.apply(self.db,self.rows)
  with self.assertRaises(ValueError):b.apply(self.db,[{**self.rows[1],'clip':'other'}])
 def test_login(self):
  d=b.apply(self.db,[{**self.rows[0],'state':'login'},self.rows[1]])
  self.assertEqual(b.plan(d,'demo',['youtube'])['youtube'],'skip: login')
if __name__=='__main__':unittest.main()
