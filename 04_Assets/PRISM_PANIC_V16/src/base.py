from pathlib import Path
import sys, numpy as np, soundfile as sf
src=Path(__file__).resolve().parents[2]/'PRISM_PANIC_V10_HYPERDRIVE'
root=Path(__file__).resolve().parents[1]
work=root/'work'
out=root/'Delivery'

sys.path.insert(0,str(src/'src'))
import render_v14_clear_lead_105mod_116snare as v
import render_v08_variants as engine
import score_v10 as sc
from score_v10 import sr,bar,step,tracks,events,K,S,H,U,RB,G,L,Q,A,P,B,J
TR=v.TR
cache=v.CACHE
v.CACHE=v.OUT_V14=v.OUT_LISTEN=work
kicks=v.build_kick_events_no_trans()
claps=v.build_extra_clap_events()
def prepare():
    lead=v.build_v14_lead_events(0.44)
    brass=v.build_dark_register_zero_dissonance_trombone(lead+v.build_v14_lead_events(0.52))
    for k,fn in [(K,lambda:v.render_tight_clean_kick_track(kicks)),
                 (S,lambda:v.render_balanced_snare_with_claps(claps)),
                 (L,lambda:v.render_unmistakable_artcore_lead(lead,bright=False)),
                 (TR,lambda:v.render_dark_velvet_trombone(brass))]:
        target=work/f'v14_{k}.wav'
        if not target.exists():
            print('V14A',k,flush=True)
            sf.write(target,fn(),sr,subtype='FLOAT')
if __name__=='__main__': prepare()
