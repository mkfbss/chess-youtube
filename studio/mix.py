import numpy as np,json
from scipy.io.wavfile import read, write
from scipy.signal import butter,sosfilt
sr=24000
mix=np.zeros((54*sr,2));rng=np.random.default_rng(44)
def add(t,z,pan=0):
 i=int(t*sr);a=mix[i:i+len(z)];a+=z[:len(a),None]*[1-pan,1+pan]
def sound(t,n,d,vol,kind='',pan=0):
 x=np.arange(round(d*sr))/sr;f=440*2**((n-69)/12);p=x*2*np.pi*f
 env=(1-np.exp(-x*450))*np.exp(-6*x/d)
 z=np.sin(p)+.27*np.sin(p*2.003)+.16*np.sin(p*3.008)
 if kind=='wood':z+=rng.normal(size=len(p))*.63+np.sin(1.64*p)
 if kind=='thud':z=np.sin(p+17*(1-np.exp(-x*34)))
 if kind=='string':
  z=sum(np.sin(k*(p+.08*np.sin(x*32))+.3*k)/k**1.32 for k in range(1,8))
  env=np.sin(np.pi*x/d)**.7
 if kind=='air':
  z=sosfilt(butter(3,f,fs=sr,output='sos'),rng.normal(size=len(x)))
  env=np.sin(np.pi*x/d)**2
 add(t,z*env*vol,pan)
for i,r in enumerate([38,34,38,33,38,41,34,33,38,34,33,38,34,33,38,33,38,38]):
 t=i*3
 if 30<=t<36:continue
 for n,p in [(r,-.2),(r+7,.4),(r+12,-.52)]:
  sound(t,n,min(4.4,54-t),.025,'string',p)
 sound(t,r,2,.055)
 sound(t+.375,r+31,2.2,.032,'',.38)
 if 9<=t<=27 or 39<=t<=45:
  for k in range(8):
   sound(t+.375*k,r+[12,19,24,19][k%4],.42,.031,'',.27*(-1)**k)
for t in [0,6.4,8.32,17.95,26.8,35.5,37.8,43.7,48.1,51.35]:
 sound(t,30,1.45,.161,'thud')
 if t:sound(t-.66,83,.78,.137,'air')
for t in [10.45,12.54,16.42,25.56,37.5,43.14,48.03]:
 sound(t,54,.14,.156,'wood');sound(t+.03,72,.066,.127,'wood');sound(t-.31,76,.43,.15,'air')
for t in [31,32,33,34]:
 sound(t,41,.39,.12,'thud');sound(t+.22,39,.32,.08,'thud');sound(t,92,.064,.07,'wood')
for i,n in enumerate([50,57,65,76]):sound(48.08+i*.07,n,3.6,.051,'',.3*(-1)**i)
mix[int(34.55*sr):int(35.5*sr)]*=.02
cues=[]
for i,l in enumerate(open('narration.txt')):
 t,_,s=l.strip().split('|');t=float(t)
 rate,z=read('takes/%s.wav'%i);assert rate==sr
 z=sosfilt(butter(2,73,btype='highpass',fs=sr,output='sos'),z)
 z=.165*z/np.sqrt(np.mean(z*z));add(t+.06,z)
 cues.append(dict(t=t,end=t+len(z)/sr+.1,text=s))
for a,b in zip(cues,cues[1:]):assert a['end']<b['t']
json.dump(cues,open('cues.json','w'))
mix[-sr:]*=np.linspace(1,0,sr)[:,None]
write('public/master.wav',sr,(np.tanh(mix)*29500).astype('int16'))
