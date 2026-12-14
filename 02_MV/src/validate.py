from pathlib import Path
import subprocess as sp
import imageio_ffmpeg,cv2,numpy as np,soundfile as sf
from scipy.signal import correlate
import json
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'Delivery'
qa=root/'checks'
ff=imageio_ffmpeg.get_ffmpeg_exe()
master=out/'Scherzo_Nero_4K.mp4';hd=out/'Scherzo_Nero_1080p.mp4'
def convert():
    common=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','19','-b:v','10M','-maxrate','18M','-bufsize','30M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',str(hd)]
    ret=sp.call([ff,'-hide_banner','-loglevel','error','-y','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',str(master),'-vf','scale_cuda=1920:1080:interp_algo=lanczos,hwdownload,format=nv12']+common)
    if ret:sp.run([ff,'-v','error','-y','-i',str(master),'-vf','scale=1920:1080:flags=lanczos']+common,check=True)
def verify(p,width,height,nframes,fps,full=True):
    cap=cv2.VideoCapture(str(p));assert cap.isOpened()
    stats=[cap.get(prop) for prop in [3,4,7,5]]
    print(p.name,stats,p.stat().st_size,flush=True)
    assert max(abs(x-y) for x,y in zip(stats,(width,height,nframes,fps)))<.05
    data=sp.check_output([ff,'-v','error','-i',str(p),'-map','0:a','-ar','44100','-ac','2','-f','f32le','-'])
    audio=np.frombuffer(data,'<f4').reshape(-1,2)
    assert abs(len(audio)/44100-nframes/fps)<.06
    assert np.std(audio)>.012
    if full:
        orig=sf.read(root/'media/Scherzo_Nero.wav',dtype='float32')[0]
        for s in (2,31,63,68,74,90,108,135,142):
            section=slice(s*44100,(s+2)*44100)
            x=orig[section,0];y=audio[section,0]
            lag=np.argmax(correlate(x,y,method='fft'))-len(y)+1
            print(s,'sec lag',lag,'corr',round(np.corrcoef(x,y)[0,1],4),flush=True)
            assert abs(lag)<=2
    if p==hd:
        times=[.45,3,5.72,11.54,20.5,27.55,30,33,39.47,46,51,55,62,66.65,69.05,73.2,78.1,85.6,92,100,111,114.5,123,130.9,137.99,140.6,142.6,144.72]
        sel={round(z*fps):j for j,z in enumerate(times)}
        sheet=Image.new('RGB',(4*448,7*252))
        low=[];last=None;count=0
        for i in range(nframes):
            assert cap.grab(),i
            if i%15!=0 and i not in sel:continue
            ok,frame=cap.retrieve();assert ok
            small=cv2.resize(frame,(192,108),interpolation=cv2.INTER_AREA).astype('f')
            if i in sel:
                j=sel[i];sheet.paste(Image.fromarray(cv2.resize(frame,(448,252),interpolation=cv2.INTER_AREA)[:,:,::-1]),(j%4*448,j//4*252))
            if i%15:continue
            if small.mean()<3:low.append(i)
            if last is not None and np.abs(small-last).mean()<.05:count+=1
            last=small
        sheet.save(qa/'master_review.jpg',quality=94)
        print('Dark sample frames',low,'duplicate intervals',count)
        assert not any(60<i<nframes-145 for i in low)
        assert count<=2
    cap.release()
if __name__=='__main__':
    verify(master,3840,2160,8686,60)
    if not hd.exists() or hd.stat().st_mtime_ns < master.stat().st_mtime_ns:convert()
    verify(hd,1920,1080,8686,60)


