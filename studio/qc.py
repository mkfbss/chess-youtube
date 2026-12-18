"""Check the actual H.264 delivery and extract frames to review."""
import json,subprocess as sp
from pathlib import Path

p=Path('out/pilot.mp4')
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
v=next(s for s in meta['streams'] if s['codec_type']=='video')
a=next(s for s in meta['streams'] if s['codec_type']=='audio')
assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']))==('h264',1080,1920,1296)
assert a['codec_name']=='aac' and a['channels']==2
assert abs(float(v['duration'])-54)<.05 and abs(float(a['duration'])-54)<.1
times=[1,7,10.9,16.8,20,24,32,36,40,42.81,44,48.8,50,52]
selection='+'.join('eq(n\\,%d)'%round(t*24) for t in times)
sp.run(['ffmpeg','-y','-v','error','-xerror','-i',p,'-vf',f'select={selection},scale=216:384,tile=5x3','-frames:v','1','out/review.jpg'],check=True)
print('Video and audio metadata OK')
