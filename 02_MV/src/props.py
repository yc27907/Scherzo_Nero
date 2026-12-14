from mesh import *
def swarm(m,n,mode):
    rng=np.random.default_rng(291+mode)
    pos=rng.uniform([-8,-1,-9],[8,11,10],(n,3))
    verts=np.array([[-.6,-1,0],[.66,-.3,.01],[-.1,1.37,.06]])
    if mode==11:
        verts=np.array([[0,0,0],[1,.25,.58],[.84,.53,-.42],[0,0,0],[.84,.53,-.42],[.28,.17,-.63],[0,0,0],[-1,.25,.58],[-.84,.53,-.42],[0,0,0],[-.84,.53,-.42],[-.28,.17,-.63]])
        pos=rng.uniform([-3,0,-3],[3,5,3],(n,3))
    if mode==8:
        verts=np.array([[-.23,-1,0],[.25,-.31,.06],[-.1,1.37,0],[-.23,-1,0],[.0,.31,-.26],[-.1,1.37,0],[.25,-.31,.06],[.0,.31,-.26],[-.1,1.37,0]])
    nr=len(verts)
    arr=np.zeros((n,nr,14),'f');arr[:,:,:3]=verts[None]*rng.uniform(.15,1,(n,1,1))*{8:.39,9:.012,11:.082,15:.065}[mode]
    arr[:,:,3:6]=pos[:,None];arr[:,:,9]={8:1.42,9:3.8,11:2.9,15:1.72}[mode]
    arr[:,:,11]=mode;arr[:,:,12:]=rng.random((n,1,2))
    arr[:,:,6:9]=rng.choice([rgb(x) for x in (['ffc85e','fff7d1','66dfff','ffffff'] if mode!=8 else ['ff2b64','7370ff','36baff','ffbb4a','82ffe6'])],size=n)[:,None]
    m.buf.append(arr.reshape(-1,14))

def spark(m):
    rng=np.random.default_rng(741)
    a=np.zeros((80*14,6,14),'f')
    a[:,:,0:3]=np.array([[-1,0,0],[0,1,0],[1,0,0],[-1,0,0],[0,-1,0],[1,0,0]])
    a[:,:,3:6]=rng.random((80*14,1,3))
    a[:,:,6:9]=1.;a[:,:,10]=np.repeat(np.arange(24,104),14)[:,None]
    a[:,:,11]=37.
    m.buf.append(a.reshape(-1,14))
