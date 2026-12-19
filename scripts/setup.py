"""Prepare the optional private renderer without changing the host Python."""
import os, subprocess, sys, venv
from pathlib import Path

root = Path(os.environ.get("SHORTS_HOME", Path.home()/".shorts-studio"))
env = root/"runtime-v1"
py = env/("Scripts/python.exe" if os.name=="nt" else "bin/python")
if sys.version_info < (3,10):
    raise SystemExit("Python 3.10+ required")
if not py.exists():
    venv.create(env, with_pip=True)
subprocess.run([str(py),"-m","pip","install","--only-binary=:all:","Pillow==12.3.0","imageio-ffmpeg==0.6.0"],check=True)
subprocess.run([str(py),"-c","import PIL, imageio_ffmpeg as f; print(PIL.__version__, f.get_ffmpeg_version())"],check=True)
print(py)
