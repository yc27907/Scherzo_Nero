from pathlib import Path
import sys,time,subprocess,os,math
import moderngl as gl
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import cv2, mido, soundfile as sf,imageio_ffmpeg
from mesh import *
from instruments import piano,organ,filaments
import props,shaders
root=Path(__file__).resolve().parent.parent
art=root/'media';out=root/'Delivery';qa=root/'checks'
for d in (art,out,qa):d.mkdir(exist_ok=True)
music=art/'Scherzo_Nero.wav'
BPM=252
fps=60
def clip(x):return max(0.,min(1.,x))
def ease(x):
    a=clip(x);return a*a*(3.-2.*a)
def window(t,a,b,s=.22):return ease((t-a)/s)*ease((b-t)/s)
def interp(a,b,t):return a+(b-a)*t
def keys():
    events=[]
    for track in mido.MidiFile(art/'Pattern183_Piano.mid').tracks:
        tick=0; active={}
        for e in track:
            tick+=e.time
            if e.type=='note_on' and e.velocity:active[e.note]=(tick,e.velocity)
            if e.type=='note_off':
                u,vel=active.pop(e.note);events.append((66+u/384,66+tick/384,e.note,vel/110))
    # The rest of the piano roll is taken from the same project score.
    events+=np.load(art/'piano.npy').tolist()
    return np.array(sorted(events,key=lambda n:n[0]))
class Sound:
    def __init__(self):
        self.events=keys()
        if not (art/'levels.npy').exists():
            x,sr=sf.read(music,dtype='float32'); x=x.mean(1)
            padded=np.pad(x,(1024,2048))
            samples=np.lib.stride_tricks.sliding_window_view(padded,2048)[::735]
            y=abs(np.fft.rfft(samples*np.hanning(2048)))
            val=np.stack([np.linalg.norm(y[:,a:b],axis=1) for a,b in [(1,7),(8,70),(120,510)]],1)
            val=np.clip(val/np.percentile(val,97,axis=0),0,1)
            np.save(art/'levels.npy',val.astype('f'))
        self.val=np.load(art/'levels.npy')
    def roll(self,b,part=-1):
        ev=self.events; i,j=np.searchsorted(ev[:,0],[b-6.,b+.2]);ev=ev[i:j]
        hit=np.zeros(110,'f');arms=[]
        for start,end,n,vel in ev:
            if part>=0 and 88<=start<104 and (vel>.84)!=bool(part):continue
            if start-.02<=b<=end+.063:hit[int(n)]=max(hit[int(n)],min(1.,vel)*ease((b-start+.02)*50)*ease((end+.063-b)*16))
        return hit
def lettering(mode):
    W,H=2304,1296
    layer=Image.new('RGBA',(W,H));draw=ImageDraw.Draw(layer)
    def line(text,y,size,space,font='BOD_R.TTF',color='#fff7db'):
        f=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
        lens=[f.getlength(ch) for ch in text];x=(W-sum(lens)-space*(len(text)-1))/2
        for l,ch in zip(lens,text):
            draw.text((x+l*.5,y),ch,font=f,fill=color,anchor='mm',stroke_width=1,stroke_fill=color)
            x+=l+space
    def motif(y):
        for j in [-1,1]:
            def pts(n):return W//2+j*n
            draw.line([(pts(32),y),(pts(335),y)],'#ffcc83',2)
            draw.polygon([(pts(18),y),(pts(0),y-10),(pts(4),y),(pts(0),y+10)],'#ffeece')
            draw.ellipse((pts(335)-3,y-3,pts(335)+3,y+3),'#ffeab8')
    if mode=='name':
        motif(481);line('SCHERZO NERO',630,175,14)
        line('A F T E R I M A G E',785,33,8,'BASKVILL.TTF','#ffe3b5')
    return layer
def upload(p,**kw):
    for k,x in kw.items():
        if k not in p:continue
        if isinstance(x,np.ndarray) and x.ndim>1:p[k].write(x.astype('f').tobytes())
        elif isinstance(x,(tuple,list,np.ndarray)):p[k].value=tuple(x)
        else:p[k].value=x
class Movie:
    def __init__(self,w,h):
        self.w=w;self.h=h;self.ar=w/h;self.s=Sound();self.ctx=c=gl.create_standalone_context(require=430)
        print(c.info['GL_RENDERER'],flush=True)
        self.p=c.program(vertex_shader=shaders.vert,fragment_shader=shaders.frag)
        self.models={}
        for name,fn in [('hall',church),('dial',clock),('piano',piano),('pipes',organ),('notes',filaments),('spark',props.spark),('dust',lambda m:props.swarm(m,4400,9)),('wings',lambda m:props.swarm(m,168,11)),('rain',lambda m:props.swarm(m,2600,15))]:
            data=Mesh();fn(data);vbo=c.buffer(data.data())
            self.models[name]=c.vertex_array(self.p,[(vbo,'3f 3f 3f 1f 1f 1f 2f','pos','normal','pigment','light','bone','fx','uv')])
        self.full={}
        for name,fs in [('compose',shaders.compose),('blur',shaders.blur),('post',shaders.post)]:
            p=c.program(vertex_shader=shaders.quad,fragment_shader=fs)
            self.full[name]=(p,c.vertex_array(p,[]))
            upload(p,img=0,halo=1,wide=2,noiseTex=3,graphic=4,aspect=self.ar)
        def target(div,depth=False,typ='f2'):
            sz=(w//div,h//div);tex=c.texture(sz,4,dtype=typ)
            tex.repeat_x=tex.repeat_y=False
            return c.framebuffer([tex],depth_attachment=c.depth_renderbuffer(sz) if depth else None)
        self.raw=target(1,True)
        self.ms=c.framebuffer([c.renderbuffer((w,h),4,samples=2,dtype='f2')],depth_attachment=c.depth_renderbuffer((w,h),samples=2))
        self.img=target(1);self.sml=[target(4),target(4)];self.big=[target(12),target(12)];self.final=target(1,False,'f1')
        a=np.random.default_rng(128).integers(0,256,(512,512,3),dtype=np.uint8)
        a[:,:,1]=cv2.resize(a[:64,:64,1],(512,512),interpolation=cv2.INTER_CUBIC)
        self.noise=c.texture((512,512),3,a.tobytes());self.noise.build_mipmaps()
        self.letters={}
        for name in ['name']:
            im=lettering(name);self.letters[name]=c.texture(im.size,4,im.tobytes());self.letters[name].build_mipmaps()
        self.ident=np.tile(np.eye(4),(110,1,1))
        upload(self.p,noiseTex=3,rig=self.ident)
    def view(self,cam,to,fov,tilt=0):
        self.cam=np.array(cam);forward=unit(np.array(to)-self.cam)
        right=unit(np.cross(forward,[0,1,0]));up=np.cross(right,forward)
        self.basis=np.stack([cos(tilt)*right+sin(tilt)*up,cos(tilt)*up-sin(tilt)*right,forward])
        self.foc=f=1/math.tan(fov*pi/360)
        v=mat();v[:3,:3]=self.basis;v=v@mat(*-self.cam)
        proj=np.array([[f/self.ar,0,0,0],[0,f,0,0],[0,0,1.0004,-.04001],[0,0,1,0.]])
        upload(self.p,vp=(proj@v).T,cam=cam)
    def draw(self,name,M=None,rig=None,refl=True):
        if M is None:M=mat()
        upload(self.p,model=M.T)
        if rig is not None:upload(self.p,rig=rig.transpose(0,2,1))
        upload(self.p,category={'hall':1,'dial':2,'piano':3,'pipes':4,'dust':5,'notes':6,'spark':7}.get(name,0))
        self.models[name].render(instances=2 if refl and self.wet>0 else 1)
        if rig is not None:upload(self.p,rig=self.ident)
    def plane(self,shader,target,src,**args):
        target.use();src.color_attachments[0].use(0)
        p,v=self.full[shader];upload(p,**args);v.render(vertices=3)
    def start(self,t):
        self.t=t;self.b=b=t*1.05;self.step=t*4.2
        self.bass,self.mid,self.high=map(float,self.s.val[min(int(t*60),len(self.s.val)-1)])
        self.hit=self.s.roll(b);self.focus=0.;self.beams=.38;self.exposure=1.;self.timewarp=0.
        self.en=.65*self.bass+.35*self.high
        self.wet=1.;self.grid=0.;self.rush=0.;self.fog=.057;self.light=1.
        self.tint=rgb('347ffa');self.accent=rgb('fe286a');self.prism=0.
        self.stress=0.;self.mono=0.;self.flash=0.;self.closing=0.;self.kaleid=0.;self.fade=1.
        self.title='name';self.opacity=0.;self.motion=0.
        self.ctx.enable(gl.DEPTH_TEST);self.ms.use();self.ms.clear(0,0,0,0);self.noise.use(3)
    def setup(self):
        upload(self.p,t=self.t,bass=self.bass,energy=self.en,rush=self.rush,tint=self.tint,accent=self.accent,lightlevel=self.light,fog=self.fog,prism=self.prism,motion=self.motion)
        upload(self.p,identity=0.,refidentity=0.,alternate=0.,flux=0.,exitstage=0.,orbs=0.,swirl=0.)
        self.p['keyboard'].write(self.hit.tobytes())
    def finish(self):
        self.ctx.copy_framebuffer(self.raw,self.ms)
        self.ctx.disable(gl.DEPTH_TEST)
        opt=dict(t=self.t,bass=self.bass,energy=self.en,tint=self.tint,accent=self.accent)
        self.plane('compose',self.img,self.raw,**opt,wet=self.wet,grid=self.grid,rush=self.rush,basis=self.basis,foc=self.foc,cam=self.cam,beams=self.beams,focus=self.focus)
        for pair,sz,src in [(self.sml,4,self.img),(self.big,15,self.sml[1])]:
            self.plane('blur',pair[0],src,threshold=.33 if sz==4 else .02,axis=(sz*1.23/self.w,0.))
            self.plane('blur',pair[1],pair[0],threshold=0.,axis=(0.,sz*1.23/self.h))
        self.sml[1].color_attachments[0].use(1);self.big[1].color_attachments[0].use(2);self.letters[self.title].use(4)
        self.plane('post',self.final,self.img,**opt,overlay=self.opacity,mono=self.mono,flash=self.flash,closing=self.closing,stress=self.stress,fade=self.fade,exposure=self.exposure)
    def pic(self):
        return Image.frombytes('RGBA',(self.w,self.h),self.final.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
