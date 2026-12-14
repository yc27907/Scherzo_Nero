from extract import readfl,edited
from pathlib import Path
from collections import Counter
import sys,json,mido,numpy as np
from scipy.optimize import linear_sum_assignment
project=Path(__file__).resolve().parents[1]
tmp=project/'work'
delivery=project/'Delivery'
for p in [tmp,delivery]:p.mkdir(exist_ok=True)
v20=project.parent/'04_Assets'/'PRISM_PANIC_V20'
sys.path.insert(0,str(v20/'src'))
import meter as source
import compose as c
from meter import sy,sr,bar,G,A,U
roles=['Melody','Left','Strings','Sub']
def midi_events(m):
    out=[]
    for i,tr in enumerate(m.tracks):
        t=0;active={}
        for e in tr:
            t+=e.time
            if e.type=='note_on' and e.velocity:
                assert e.note not in active
                active[e.note]=(t,e.velocity)
            if e.type=='note_off' or e.type=='note_on' and not e.velocity:
                start,vel=active.pop(e.note)
                out.append((start,e.note,t-start,vel,i))
        assert not active
    return sorted(out)

def get_score():
    stored=tmp/'pattern183.json'
    if not stored.exists():
        ppq,patterns,*_=readfl(edited)
        data=patterns[183]
        assert ppq==96 and len(data)==218 and all(e[1]==20 and e[-1]==120 for e in data)
        stored.write_text(json.dumps(data))
    raw=json.loads(stored.read_text())
    rows=sorted((t,n,d,v) for t,_,d,n,v,*_ in raw)
    old=midi_events(mido.MidiFile(v20/'Delivery'/'V20_Bridge_252BPM.mid'))
    ref=np.array([(t//10,n,(t+d)//10-t//10,v) for t,n,d,v,i in old])
    cost=(abs(np.array(rows)[:,None,:]-ref[None,:,:])*[3,9,1,2]).sum(axis=2)
    r,j=linear_sum_assignment(cost)
    notes={k:[] for k in roles}
    for ix,oid in zip(r,j):
        t,n,d,vel=rows[ix]
        k=roles[old[oid][4]]
        if cost[ix,oid]>6:
            assert k=='Melody'
        notes[k].append((t,n,d,vel))
    assert Counter(rows)==Counter(x for ns in notes.values() for x in ns)
    print('events',[(k,len(ns)) for k,ns in notes.items()])
    return notes

def export_midi(notes,solo):
    mf=mido.MidiFile(type=1,ticks_per_beat=96)
    for i,(role,events) in enumerate(notes.items()):
        tr=mido.MidiTrack();mf.tracks.append(tr)
        tr.append(mido.MetaMessage('track_name',name=role if not solo else 'Piano '+role))
        if not i:
            tr.append(mido.MetaMessage('set_tempo',tempo=238095))
            tr.append(mido.MetaMessage('time_signature',numerator=4,denominator=4))
        tr.append(mido.Message('program_change',channel=i,program=0 if solo else [0,0,48,38][i]))
        msgs=[]
        for t,n,d,v in events:msgs.extend([(t,1,n,v),(t+d,0,n,0)])
        last=0
        for t,on,n,v in sorted(msgs):
            tr.append(mido.Message('note_on' if on else 'note_off',note=n,channel=i,time=t-last,velocity=v))
            last=t
        tr.append(mido.MetaMessage('end_of_track',time=5376-last))
    name='Pattern183_Piano.mid' if solo else 'V21_Bridge_252BPM.mid'
    mf.save(delivery/name)
    check=midi_events(mido.MidiFile(delivery/name))
    assert check==sorted((t,n,d,v,i) for i,ns in enumerate(notes.values()) for t,n,d,v in ns)
def render_score():
    notes=get_score()
    for solo in [True,False]:export_midi(notes,solo)
    c.tmp=tmp
    pans=[.045,-.14,.0,0]
    tracks={}
    for i,(k,ns) in enumerate(notes.items()):
        tracks[k]=[(t/24,n,d/24,vel/97,([-0.55,.34,.52][j%3] if i==2 else pans[i])) for j,(t,n,d,vel) in enumerate(ns)]
    c.synth(tracks,'B')
    # Play back the unarranged piano roll with every voice on Stage Grand.
    x=np.zeros((16*bar,2),'f')
    for ns in notes.values():
        for t,n,d,vel in ns:
            offset=round(t*bar/384)
            z=sy.render_piano(n,d*bar/(384*sr),'soft').copy()
            count=round(sr*.48)
            z[-count:]*=(.5+.5*np.cos(np.linspace(0,np.pi,count)))[:,None]
            x[offset:offset+len(z)]+=z*vel/100
    x=c.add_space(x,.17,1.1,.02)
    x=x[:15*bar]
    x[-4000:]*=np.linspace(1,0,4000)[:,None]
    x*=.86/np.max(abs(x))
    import soundfile as sf
    sf.write(delivery/'Pattern183_Piano.wav',x,sr,subtype='PCM_24')
if __name__=='__main__':render_score()
