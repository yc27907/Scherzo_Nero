import numpy as np, math, random
from math import sin,cos,pi,sqrt
tau=2*pi
def mat(x=0,y=0,z=0):
    m=np.eye(4);m[:3,3]=x,y,z;return m
def scale(x,y=None,z=None):return np.diag([x,x if y is None else y,x if z is None else z,1.])
def rx(a):
    c,s=cos(a),sin(a)
    return np.array([[1.,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1]])
def ry(a):
    c,s=cos(a),sin(a)
    return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def rz(a):
    c,s=cos(a),sin(a)
    return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1.,0],[0,0,0,1]])
def unit(x):return x/(np.linalg.norm(x)+1e-12)
def link(a,b):
    a,b=np.array(a),np.array(b);Y=b-a;X=unit(np.cross(Y,[0,0,1] if abs(unit(Y)[2])<.96 else [1,0,0]))
    m=mat(*a);m[:3,:3]=np.stack([X,Y,unit(np.cross(X,Y))],1);return m
def rgb(s):
    if not isinstance(s,str):return np.array(s)
    return np.array([int(s[i:i+2],16) for i in (0,2,4)])/255.
def col(s,f):return rgb(s)*f
class Mesh:
    def __init__(self):self.buf=[];self.g=0;self.m=mat();self.fx=0
    def at(self,g,m=None,fx=0):
        self.g=g;self.m=mat() if m is None else m;self.fx=fx
    def faces(self,points,c,e=0,uv=None,fx=None):
        p=np.array(points,dtype=float).reshape(-1,3,3)@self.m[:3,:3].T+self.m[:3,3]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        a=np.empty((len(p),3,14),'f');a[:,:,:3]=p;a[:,:,3:6]=n[:,None,:];a[:,:,6:9]=rgb(c);a[:,:,9]=e;a[:,:,10]=self.g;a[:,:,11]=self.fx if fx is None else fx;a[:,:,12:]=0 if uv is None else np.array(uv).reshape(-1,3,2)
        self.buf.append(a.reshape(-1,14))
    def quad(self,a,b,c,d,color,e=0,fx=None):
        self.faces([a,b,c,a,c,d],color,e,[(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)],fx)
    def box(self,center,size,c,e=0,r=None):
        p=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)])*np.array(size)*.5
        if r is not None:p=p@r[:3,:3].T
        p+=center;self.faces(p[[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,1,2,6,1,6,5,0,4,7,0,7,3]],c,e)
    def grid(self,p,c,e=0,loop=True):
        p=np.array(p);a=p[:-1];b=p[1:];v=np.stack([a,b,np.roll(b,-1,1),a,np.roll(b,-1,1),np.roll(a,-1,1)],2)
        self.faces(v if loop else v[:,:-1],c,e)
    def lathe(self,rings,c,e=0,N=24,wave=0):
        ang=np.arange(N)*tau/N
        p=[]
        for y,rad,depth,x,z in rings:
            r=1+wave*np.cos(ang*12+y*1.75)
            p.append(np.stack([x+rad*r*np.cos(ang),np.full(N,y),z+depth*r*np.sin(ang)],1))
        self.grid(p,c,e)
    def ball(self,o,r,c,e=0,N=10):
        x,y,z=o;w,h,d=[r]*3 if np.isscalar(r) else r
        self.lathe([(y+h*sin(t),w*cos(t),d*cos(t),x,z) for t in np.linspace(-pi/2,pi/2,N//2+1)],c,e,N)
    def rod(self,a,b,r,c,e=0,r2=None,N=7):
        save=self.m;self.m=save@link(a,b);s=r if r2 is None else r2
        self.lathe([(0,r,r,0,0),(1,s,s,0,0)],c,e,N);self.m=save
    def ring(self,x,y,z,r,w,c,e=0,N=100,lo=0,hi=tau):
        t=np.linspace(lo,hi,N+1);p=np.stack([np.cos(t),np.sin(t),t*0],1)
        self.grid([p*(r-w/2)+(x,y,z),p*(r+w/2)+(x,y,z)],c,e,False)
    def ribbon(self,points,c,e=0):
        self.grid([[(x-w,y,z),(x,y,z+w*.37),(x+w,y,z)] for x,y,z,w in points],c,e,False)
    def data(self):return np.concatenate(self.buf)
ink='110f22';black='080814';gold='d7a352';ivory='fff3d6';ice='84eaff';red='f42956';steel='302947'
def pol(r,t,z=0):return [r*cos(t),r*sin(t),z]
def arch(m,width,height,z,w,color,e=0):
    r=width*2
    for sign in (-1,1):
        lo=0 if sign==1 else pi*2/3
        m.ring(-sign*width,height,z,r,w,color,e,32,lo,lo+pi/3)
        m.box((sign*width,height/2,z),(w,height,w),color,e)
def church(m):
    # ribbed vaults, bundled piers and illuminated lancets
    for row in range(-4,5):
        z=row*3.95
        m.at(0)
        for radius,w,c,e in [(4,.26,steel,0),(3.84,.038,gold,.28),(4.16,.066,'777198',.04),(3.68,.02,ice,.6)]:
            arch(m,radius,5.4,z,w,c,e)
        for s in [-1,1]:
            x=4*s
            m.at(0,mat(x,0,z))
            for j in range(8):
                th=tau*j/8;u=.24*cos(th);v=.24*sin(th)
                m.rod((u,0,v),(u,5.55,v),.112,'292639',.025,N=6)
                m.rod((1.49*u,0,1.49*v),(1.49*u,5.44,1.49*v),.016,gold,.35,N=4)
            for h,r in [(0,.54),(.18,.48),(.37,.41),(4.99,.4),(5.18,.48),(5.37,.57)]:
                m.box((0,h,0),(r*2,.18,r*2),steel,.025)
                m.box((0,h+.09,0),(r*2,.025,r*2),gold,.42)
            m.at(0,mat(x,0,z+1.975)@ry(-s*pi/2))
            arch(m,1.56,5.42,0,.19,steel)
            arch(m,1.38,5.42,.05,.037,gold,.56)
            for j in (-1,0,1):
                m.at(0,mat(x+s*1.3,0,z+1.975+s*j*1.19)@ry(-s*pi/2))
                h=6.8 if j==0 else 5.9
                arch(m,.56,h,0,.079,gold,.3)
                m.quad((-.52,.7,0),(.52,.7,0),(.52,h+.88,0),(-.52,h+.88,0),'ffffff',.95,2)
            m.at(0,mat(x,0,z))
            for dx in [-.27,0,.27]:
                h=1.23+.28*cos(dx*11+row)
                m.rod((-.55*s,.02,dx),(-.55*s,h,dx),.038,ivory,.3)
                m.ball((-.55*s,h+.075,dx),(.035,.112,.035),'ffae49',5,6)
    for side in [1,-1]:
        m.at(0,ry(pi if side<0 else 0)@mat(0,5.1,-11.9))
        for R,w,c,e in [(4.32,.3,ink,0),(4.34,.057,gold,.72),(4.1,.083,gold,.51),(4.57,.018,ivory,1.1)]:
            m.ring(0,0,0,R,w,c,e,160)
        m.quad((-4.15,-4.15,0),(4.15,-4.15,0),(4.15,4.15,0),(-4.15,4.15,0),ivory,1.45,1)
        for i in range(48):
            a=tau*i/48
            m.rod(pol(4.3,a),pol(4.84+.19*(i%2),a),.052,gold,.42,0)
    m.at(0)
def clock(m):
    m.at(0)
    for R,w,c,e in [(1,.025,gold,.7),(.99,.006,ivory,1.8),(.969,.002,ivory,.7),(.915,.004,gold,1),(.79,.012,gold,.6),(.765,.003,ice,1.1),(.60,.004,gold,.4),(.14,.022,gold,.6),(.11,.003,ivory,1.7)]:
        m.ring(0,0,0,R,w,c,e,192)
    roman=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
    for i in range(120):
        m.at(0,rz(-i*tau/120))
        m.box((0,.947,0),(.007 if i%5==0 else .003,.063 if i%5==0 else .028,.006),ivory,.95)
        if i%10:continue
        t=roman[i//10];width=sum(.046 if u!='I' else .022 for u in t)
        p=-width/2
        for u in t:
            w=.046 if u!='I' else .022
            for a in [-1,1] if u!='I' else [0]:
                x=p+w*.5
                m.rod((x+a*.019,.893,.001),(x-(a*.019 if u=='X' else 0),.815,.001),.0045,ivory,1.3,N=4)
            p+=w
        m.ring(0,.47,0,.287,.003,gold,.9,48)
        m.rod((0,.118,0),(0,.78,0),.003,gold,.95,N=4)
        m.faces([(0,.73,.001),(-.036,.66,0),(0,.56,0),(0,.73,.001),(.036,.66,0),(0,.56,0)],gold,.88)
    for j in [1,2]:
        m.at(j);r=.86 if j==1 else .62
        m.rod((0,-.26,.02),(0,r,.02),.009,ivory,1.7,.004)
        m.ring(0,r-.15,.02,.051,.012,gold,1.2,30)
        m.faces([(0,r,.02),(-.052,r-.1,.02),(.052,r-.1,.02)],ivory,1.7)
        m.ball((0,-.26,.02),.03,gold,1.6)
    m.at(0);m.ball((0,0,.045),.034,gold,.85,20)

