from pathlib import Path
import sys
folder=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(folder.parent/'PRISM_PANIC_V16'/'src'))
from base import *
from scipy.signal import find_peaks
sy=v.sy
def measure(x,n,verbose=False):
    z=x[round(.045*sr):round(.65*sr)].mean(axis=1)
    fft=abs(np.fft.rfft(z*np.hanning(len(z)),sr*4))
    idx=find_peaks(fft,distance=20,height=fft.max()*.04)[0]
    idx=idx[fft[idx].argsort()[::-1]]
    f=sy.hz(n)
    near=np.arange(round(f*4*.82),round(f*4*1.20))
    ii=near[np.argmax(fft[near])]
    delta=1200*np.log2(ii/(4*f))
    if verbose or abs(delta)>12 or fft[ii]/fft.max()<.13: print(n,round(f,2),round(delta,2),'cents',round(fft[ii]/fft.max(),2),'peaks',idx[:6]/4)
if __name__=='__main__':
    print('strings')
    for n in [50,52,53,55,56,57,58,59,60,61,62,63,64,65,67]:
        measure(sy.render_strings(n,.8,'strings'),n,True)
    print('choir and harpsy')
    for n,fp in [(57,'Legacy/Instruments/Choirs/CHR_Aah_A3.wav'),(60,'Legacy/Instruments/Strings/STR_Harpsy_C4.wav')]:
        measure(sy.read_audio(str(sy.FL/fp)),n,True)
    print('brass')
    import render_v13_register_clean_48s_swing as br
    measure(sf.read(br.ONESHOTS/br.TROMB_WAV_NAME)[0],45,True)
    print('piano')
    for n in range(38,90):
        if n%12 in (3,6):continue
        measure(sy.render_piano(n,.8,'soft'),n,True)
    print('done')
