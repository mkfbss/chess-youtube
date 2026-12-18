"""Stereo accents linked to the tactical lines, camera cuts and locked squares."""
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt

sr,source=read('public/master.wav')
out=source.astype(float)/32768
rng=np.random.default_rng(33)

def layer(t,y,pan=0):
    i=round(t*sr)
    out[i:i+len(y)]+=y[:,None]*np.array([1-pan,1+pan]).T

for frame in [86,200,851,888,1014,1103,1183,1234]:
    x=np.arange(int(.43*sr))/sr
    sweep=sosfilt(butter(2,2000,fs=sr,output='sos'),rng.normal(size=len(x)))
    layer(frame/24-.22,.103*sweep*np.sin(np.pi*x/.43)**4, .8*(x/.215-1))

for t,freq in [(9,294),(14.76,392),(16.5,440),(18.42,587),(21.84,294),(38.45,392),(46.51,440)]:
    x=np.arange(round(sr*.58))/sr
    env=np.sin(np.pi*x/.58)**2
    layer(t,.019*env*np.sin(2*np.pi*freq*(x+.52*x*x)),.45*(x/.29-1))

for i,t in enumerate([22.52,45.88,46.12,46.36]):
    x=np.arange(round(sr*.36))/sr
    layer(t,np.exp(-23*x)*(.055*np.sin(2*np.pi*(630-57*i)*x)+.11*np.sin(2*np.pi*(130-10*i)*x)+.04*rng.normal(size=len(x))),.24)
assert np.max(abs(out))<1
write('out/mix-v2.wav',sr,(out*32767).astype(np.int16))
