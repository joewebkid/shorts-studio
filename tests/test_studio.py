import json, os, sys, tempfile, subprocess, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import studio as s

class Studio(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        s.HOME=self.root/"private"
        self.p=self.root/"episode"
        s.init(self.p,"demo",True)
    def test_timing(self):
        out,_,_,d=s.kit(self.p)
        self.assertEqual(d,6)
        self.assertIn("00:00:06,000",(out/"speech.srt").read_text("utf8"))
        self.assertNotEqual(out,s.kit(self.p)[0])
    def test_new_only(self):
        with self.assertRaises(FileExistsError):s.init(self.p,"demo",True)
        with self.assertRaises(ValueError):s.channel("../a")
    def test_wrong_channel_and_missing(self):
        f=self.root/"data.csv"
        f.write_text("channel_id,video_id,start,end,views,likes\nsample,v,2026-01-01,2026-01-02,0,\n")
        with self.assertRaises(ValueError):s.stats(self.p,f)
        account=s.channel("demo")/"account.json"
        account.write_text('{"channel_id":"other"}')
        with self.assertRaises(ValueError):s.stats(self.p,f)
        account.write_text('{"channel_id":"sample"}')
        s.stats(self.p,f)
        self.assertIsNone(s.read(self.p/"analytics/v01/metrics.json")[0]["like_rate_pct"])
    def test_brand(self):
        b=s.read(self.p/"brand.json")
        b["ink"]=b["accent"]
        with self.assertRaises(ValueError):s.brand(b)
    def test_episode_isolation(self):
        before=s.read(self.p/"brand.json")
        (s.channel("demo")/"brand.json").write_text("{}")
        self.assertEqual(before,s.read(self.p/"brand.json"))
    def test_render(self):
        if not os.getenv("SHORTS_RENDER_TEST"):self.skipTest("Run with SHORTS_RENDER_TEST=1 after setup")
        def run(*args):
            subprocess.run([sys.executable,"-B",s.__file__,args[0],self.p,*args[1:]],env=dict(os.environ,SHORTS_HOME=str(self.root/"isolated")),check=True)
        j=s.read(self.p/"episode.json")
        j["scenes"][1]["effect"]="paper"
        (self.p/"episode.json").write_text(json.dumps(j))
        run("effects")
        fx=self.p/"effects/v01/fx.wav"
        run("clean","--audio",fx)
        run("render","--preview","--fx",fx)
        video=self.p/"exports/v01/picture.mp4"
        run("remix","--picture",video,"--audio",self.p/"voice/v01/clean.wav")
        self.assertTrue((self.p/"exports/v02/mix.mp4").stat().st_size>1000)
        j["scenes"][0]["visual"]=str(video)
        (self.p/"episode.json").write_text(json.dumps(j))
        run("render","--audio",fx,"--fx",fx)
        self.assertTrue((self.p/"exports/v03/mix.mp4").stat().st_size>1000)
if __name__=="__main__":unittest.main()
