from recover import render_score, project, v20
from meter import *
project=Path(__file__).resolve().parents[1]
tmp=project/'work'
delivery=project/'Delivery'
v.CACHE=v.OUT_V14=v.OUT_LISTEN=tmp

def read(p):return sf.read(p,dtype='float32')[0]
def build(save_stems=None):
    stems={k:read(work/f'v14_{k}.wav' if k in [K,S,L,TR] else cache/f'raw_{k}.wav') for k in tracks+[TR]}
    for k in (G,A,B,P):
        stems[k][64*bar:81*bar]=read(work/'bridge'/f'raw_{k}.wav')[64*bar:81*bar]
    stems[J][72*bar:76*bar]*=10**(np.interp(np.arange(4*bar)/bar,[0,1,2,4],[-7,-4,-2,0])[:,None]/20)
    recut(stems[J])
    start=66*bar
    end=80*bar
    for k in (G,A,B,P,TR,U):
        lead_in=round(.105*sr)
        stems[k][start-lead_in:start]*=(.5+.5*np.cos(np.linspace(0,np.pi,lead_in)))[:,None]
        stems[k][start:end]=0
    for key in 'B':
        for k in (G,A,U):
            stems[k][start:end]=read(tmp/f'{key}_{k}.wav')[:end-start]
        if save_stems is not None:
            save_stems(stems)
        v.master_v14('mix'+key,stems,kicks,list(events[S])+claps,lead_db=2.8,lead_48s_lift=3.8)
if __name__=='__main__':build()
