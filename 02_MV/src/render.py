from direct import *
# Convert display RGB to Rec.709 limited range in planar order on the GPU.
cs="""#version 430
layout(local_size_x=256) in;
layout(std430,binding=0) buffer Output { uint data[]; };
uniform sampler2D shot;
uniform int W,H;
void main(){
 int ix=int(gl_GlobalInvocationID.x),s=W*H;
 if(ix>=s*3/8)return;
 int i=ix*4;bool y=i<s;
 bool u=i<s+s/4;
 int idx=y?i:(i-s)%(s/4);
 int width=y?W:W/2;
 int row=idx/width,col=idx%width;
 vec3 k=y?vec3(.2126,.7152,.0722)*219.:(u?vec3(-.11457,-.38543,.5):vec3(.5,-.45415,-.04585))*224.;
 uint val=0u;
 for(int j=0;j<4;j++){
    vec3 c=textureLod(shot,vec2((col+j+.5)/float(width),1.-(row+.5)/(y?float(H):float(H/2))),0.).rgb;
    val|=uint(round((y?16.:128.)+dot(c,k)))<<(j*8);
 }
 data[ix]=val;
}
"""
def make(w=3840,h=2160,preview=False):
    m=Director(w,h)
    ctx=m.ctx;prog=ctx.compute_shader(cs);upload(prog,W=w,H=h,shot=0)
    length=sf.info(music).duration
    count=round(length*fps)
    target=qa/'probe.mp4' if preview else out/'Scherzo_Nero_4K.mp4'
    buffers=[ctx.buffer(reserve=w*h*3//2) for _ in range(3)]
    def gpu(i):
        if preview:
            t=[3.2,11.,18.,29.,36.,47.,66.,71.,86.,98.,119.,123.][(i//20)%12]+i%20/fps
        else:t=i/fps
        m.frame(t)
        v=buffers[i%3];v.bind_to_storage_buffer(0);m.final.color_attachments[0].use(0);prog.run(math.ceil(w*h*3/8/256));ctx.memory_barrier()
    num=240 if preview else count
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-i',str(music),'-map','0:v','-map','1:a','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','17','-b:v','42M','-maxrate','76M','-bufsize','110M','-g','120','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-t',str(length if not preview else num/fps),'-metadata','title=Scherzo Nero','-movflags','+faststart',str(target)]
    # On Windows give the raw frame stream enough room for asynchronous readback.
    if os.name=='nt':
        import msvcrt,ctypes
        rd,wr=ctypes.c_void_p(),ctypes.c_void_p()
        if not ctypes.windll.kernel32.CreatePipe(ctypes.byref(rd),ctypes.byref(wr),None,4194304):
            raise ctypes.WinError()
        with os.fdopen(msvcrt.open_osfhandle(rd.value,os.O_RDONLY|os.O_BINARY),'rb',buffering=0) as pipe:
            proc=subprocess.Popen(cmd,stdin=pipe)
        proc.stdin=os.fdopen(msvcrt.open_osfhandle(wr.value,os.O_WRONLY|os.O_BINARY),'wb')
    else:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    pool=ThreadPoolExecutor(max_workers=1)
    pending=None
    start=time.monotonic()
    try:
        for i in range(num+2):
            if i<num:gpu(i)
            if i>=2:
                buf=buffers[(i-2)%3].read()
                if pending:pending.result()
                pending=pool.submit(proc.stdin.write,buf)
            if i%360==0 or i==num:print(f'{i} / {num}, {time.monotonic()-start:.2f} seconds',flush=True)
    finally:
        pool.shutdown(wait=True)
        proc.stdin.close();rc=proc.wait()
    assert rc==0
    print(target,target.stat().st_size,flush=True)
if __name__=='__main__':make(preview='probe' in sys.argv)

