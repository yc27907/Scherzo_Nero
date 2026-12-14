from mix21 import *
import subprocess
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def db(x):return 10*np.log10(1e-12+np.mean(x*x))
def pk(x):return np.max(np.abs(signal.resample_poly(x,4,1,axis=0)))
def mp3(path):
    dest=path.with_suffix('.mp3')
    subprocess.run([sy.FF,'-v','error','-y','-i',str(path),'-b:a','320k',str(dest)],check=True)
    assert sf.info(path).frames==sf.info(dest).frames
    return dest
def export(key):
    orig=read(v20/'Delivery'/'32_V20_HYPERDRIVE.wav')
    rev=read(tmp/f'mix{key}.wav')
    a,b=66*bar,80*bar
    t=np.arange(a,b)/bar
    # Match the softer instrumentation to the preceding piano and the snare entry.
    levels=PchipInterpolator([65.8,66,67.3,69.3,71.7,72.3,73,74.4,76,77.45,78.7,79.35,80],
                            [0,1.54,2.31,2.22,2.13,1.25,1.23,1.55,1.4,.82,1.0,1.52,1.45])(t)
    x=rev[a:b]*10**(levels[:,None]/20)
    p=signal.resample_poly(x,4,1,axis=0)
    env=maximum_filter1d(np.max(abs(p),axis=1),size=2600)
    g=uniform_filter1d(np.minimum(1,.908/np.maximum(env,.0001)),1450)[::4]
    x*=g[:,None]
    w=.5-.5*np.cos(np.pi*np.interp(t,[a/bar,66.12,79.995,80],[0,1,1,0]))
    final=orig.copy()
    final[a:b]+=w[:,None]*(x-orig[a:b])
    path=delivery/'33_V21_HYPERDRIVE.wav'
    sf.write(path,final,sr,subtype='PCM_24')
    y=read(path)
    assert np.array_equal(y[:a],orig[:a]) and np.array_equal(y[b:],orig[b:])
    assert np.isfinite(y).all() and np.max(abs(y))<1 and pk(y[a:b])<.94
    print(key,'transition peak',20*np.log10(pk(y[a:b])),'gain reduction',20*np.log10(min(g)),'rms', [round(float(db(y[i*bar:(i+1)*bar])),2) for i in range(65,81)],flush=True)
    mp3(path)
    clip=y[61*sr:79*sr].copy()
    fade=np.sin(np.linspace(0,np.pi/2,round(sr*.16)))[:,None]**2
    clip[:len(fade)]*=fade
    clip[-len(fade):]*=fade[::-1]
    preview=tmp/'V21_Bridge.wav'
    sf.write(preview,clip,sr,subtype='PCM_24')
    preview_mp3=mp3(preview)
    (delivery/preview_mp3.name).write_bytes(preview_mp3.read_bytes())
if __name__=='__main__':
    render_score()
    build()
    export('B')
