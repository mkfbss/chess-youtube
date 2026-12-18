from pathlib import Path
import numpy as np, sherpa_onnx as so
from scipy.io.wavfile import write
import os
d=os.environ.get('KOKORO','.models/kokoro-en-v0_19')+'/'
m=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data')
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=m,num_threads=3)))
Path('takes').mkdir(exist_ok=True)
for i,l in enumerate(open('narration.txt')):
 start,speed,line=l.strip().split('|')
 a=np.asarray(t.generate(line,sid=4,speed=float(speed)).samples,dtype='f')
 idx=np.flatnonzero(abs(a)>.004);a=a[max(0,idx[0]-1500):idx[-1]+2400]
 print(i,start,len(a)/24000,line,flush=True)
 write(f'takes/{i}.wav',24000,a)
