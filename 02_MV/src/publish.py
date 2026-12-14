"""Export the uninterrupted middle section and a few stills from the final masters."""
from pathlib import Path
import subprocess as sp
import zipfile
import soundfile as sf
import numpy as np
from scipy.signal import correlate
from validate import verify, root, out, qa, master, hd, ff

fps=60
clip=out/'Scherzo_Nero_61s-99s.mp4'

def ffmpeg(*args):
    sp.run([ff,'-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)

def extract():
    # Bars 64-104. Choose nearest video frames once and use these boundaries for sound too.
    first=round(64*20/21*fps)
    total=round(104*20/21*fps)-first
    secs=total/fps
    finish=secs-.48
    ffmpeg('-ss',f'{first/fps:.9f}','-i',hd,'-ss',f'{first/fps:.9f}','-i',root/'media/Scherzo_Nero.wav',
           '-map','0:v:0','-map','1:a:0','-t',f'{secs:.9f}',
           '-vf',f'fade=in:d=0.18,fade=out:st={finish}:d=0.48',
           '-af',f'afade=in:d=0.08,afade=out:st={finish}:d=0.48',
           '-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','19','-b:v','12M',
           '-maxrate','18M','-bufsize','31M','-pix_fmt','yuv420p','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k',
           '-metadata','title=Scherzo Nero | Afterimage | Piano excerpt','-movflags','+faststart',clip)
    verify(clip,1920,1080,total,fps,False)
    raw=sp.check_output([ff,'-v','error','-i',str(clip),'-map','0:a','-ar','44100','-ac','2','-f','f32le','-'])
    audio=np.frombuffer(raw,'<f4').reshape(-1,2)
    original=sf.read(root/'media/Scherzo_Nero.wav',dtype='float32')[0]
    for second in (63,69,74,90,96):
        a=original[44100*second:44100*(second+1),0]
        z=(second*fps-first)*735
        b=audio[z:z+44100,0]
        offset=np.argmax(correlate(a,b,method='fft'))-len(b)+1
        print('Excerpt at original second',second,'offset in samples',offset,flush=True)
        assert abs(offset)<=2
    ffmpeg('-xerror','-i',clip,'-f','null','-')

def stills():
    for name,t in [('reflection',18.16),('dialogue',47.08),('bridge',75.46),('return',117.4),('coda',141.46)]:
        ffmpeg('-ss',t,'-i',master,'-map','0:v:0','-vf','scale=1280:720:flags=lanczos','-frames:v',1,'-q:v',2,qa/(name+'.jpg'))

def archive():
    path=out/'Scherzo_Nero_Afterimage_Source.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for folder in ('src','media'):
            for p in sorted((root/folder).iterdir()):
                if p.is_file() and p.suffix in ('.py','.md','.txt','.wav','.mid','.npy'):
                    z.write(p,p.relative_to(root))
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        print('Source package',path.stat().st_size,'bytes',len(z.namelist()),'files')
if __name__=='__main__':
    extract()
    stills()
    archive()
