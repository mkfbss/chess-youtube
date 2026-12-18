"""Prepare clean camera plates for Remotion after Blender renders to out/motion."""
from pathlib import Path
import subprocess as sp
Path("public/motion").mkdir(exist_ok=True)
for shot,count in [('crown',44),('tower',58),('offer',21),('prison',32),('final',26)]:
    files=sorted(Path('out/motion').glob(shot+'*.jpg'))
    assert len(files)==count,shot
    sp.run(['ffmpeg','-v','error','-y','-framerate','12','-i','out/motion/'+shot+'%03d.jpg','-vf','hqdn3d=4:4:3:3,unsharp=5:5:0.38:3:3:0','-q:v','2','-start_number','0','public/motion/'+shot+'%03d.jpg'],check=True)
