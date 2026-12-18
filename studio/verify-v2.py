from pathlib import Path
import json
import subprocess as sp
import numpy as np
p=Path("out/betrayal-v2.mp4")
meta=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-of","json",p]))
v=next(s for s in meta["streams"] if s["codec_type"]=="video")
a=next(s for s in meta["streams"] if s["codec_type"]=="audio")
assert (v["codec_name"],v["width"],v["height"],int(v["nb_frames"]))==("h264",1080,1920,1296)
assert a["codec_name"]=="aac" and a["channels"]==2
assert abs(float(v["duration"])-54)<.05 and abs(float(a["duration"])-54)<.1
# Read the continuous amber perimeter on each unobscured board frame.
cmd=['ffmpeg','-loglevel','error','-xerror','-i',p,'-vf',r"select='between(n,206,845)+between(n,894,1008)+between(n,1109,1177)',crop=900:900:90:510,format=gray",'-fps_mode','passthrough','-f','rawvideo','-']
proc=sp.Popen(cmd,stdout=sp.PIPE)
centers=[]
while True:
 data=proc.stdout.read(900*900)
 if not data:break
 y=np.frombuffer(data,dtype=np.uint8).reshape(900,900)
 bounds=[]
 for view in (y.T,y):
  edge=view[:,80:820].mean(axis=1)
  lo=np.flatnonzero(edge[:18]>134)[0]
  hi=np.flatnonzero(edge[882:]>134)[-1]+882
  assert min(edge[lo],edge[hi])>134
  bounds.append((lo+hi+1)/2)
 centers.append(np.array(bounds)+[90,510])
assert proc.wait()==0 and len(centers)==824,len(centers)
error=np.max(abs(np.array(centers)-[540,960]),axis=0)
assert max(error)<=0.5
print(len(centers),'board frames checked, maximum error in pixels',error)
times=[.8,3,4,7,9,10.23,13,16.2,20,23,26,29,33,36,40,42.8,44.4,47.8,48.8,50,52]
sel='+'.join('eq(n\\,%d)'%round(t*24) for t in times)
sp.run(['ffmpeg','-v','error','-xerror','-y','-i',p,'-vf',f'select={sel},scale=216:384,tile=5x5','-frames:v','1','out/review-v2.jpg'],check=True)
