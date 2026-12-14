from pathlib import Path
import sys
project=Path(__file__).resolve().parents[1]
v17=project.parent/'PRISM_PANIC_V17'
sys.path.append(str(v17/'src'))
import compose as c
from compose import *
delivery=project/'Delivery'
tmp=project/'work'

c.delivery=delivery
c.tmp=tmp
v.CACHE=v.OUT_V14=v.OUT_LISTEN=tmp
# Time, pitch, length in sixteenths, velocity. V17B harmony and rhythm section.
lines=[
 [(0,'D5',5.4,1.12),(6,'A4',1.7,.84),(8,'F5',3.6,1.02),(12,'D5',3.4,.94)],
 [(0,'E5',7.4,1.09),(8,'B4',3.4,.93),(12,'G#4',3.3,.84)],
 [(0,'A4',5.6,1.08),(6,'E5',1.7,.9),(8,'C5',5.6,1.01),(14,'A4',1.6,.77)],
 [(0,'G4',3.5,.98),(4,'E5',5.5,1.05),(10,'C5',4.1,.92)],
 [(0,'C5',5.6,1.05),(6,'A4',1.6,.88),(8,'F5',3.6,1.07),(12,'C5',3.3,.95)],
 [(0,'B4',5.4,1.02),(6,'G4',1.7,.83),(8,'D5',6.0,1.06)],
 [(0,'F5',5.5,1.13),(6,'C5',5.4,1.01),(12,'A4',3.5,.91)],
 [(0,'D5',5.5,1.09),(6,'B4',1.65,.89),(8,'G4',3.5,.91),(12,'B4',3.5,.96)],
 [(0,'C5',5.6,1.15),(6,'A4',1.7,.9),(8,'E5',6.3,1.09)],
 [(0,'E5',3.35,1.01),(4,'G5',3.5,1.14),(8,'E5',3.6,1.05),(12,'C5',3.55,.97)],
 [(0,'D5',5.5,1.14),(6,'A4',1.7,.89),(8,'F5',3.6,1.11),(12,'D5',3.4,.99)]]
def compose_bridge():
    orig=c.score('B')
    notes={k:list(ns) for k,ns in orig.items()}
    notes['Melody']=[]
    for i,row in enumerate(lines):
        for t,s,d,vel in row:
            notes['Melody'].append((16*i+t+(.07 if t==6 else 0),note(s),d,vel,.045))
    # Retain the V17B cadence including the original lead-in to A4.
    notes['Melody'] += [e for e in orig['Melody'] if e[0]>=11*16]
    # Use alternating chord tones with an inner pedal. Keep V17B's onsets and bass.
    shapes={
      7:[[2,0,1,0,2,1,0],[1,0,2,1,3,1,0],[2,1,0,1,0,2,1]],
      5:[[2,0,1,0,1],[1,0,2,1,0]],
      11:[[2,1,0,2,1,3,1,2,1,0,1],[1,0,2,1,0,2,1,0,2,1,0]]}
    notes['Left']=[]
    for i,(chord,_) in enumerate(songs['B']):
        left=[e for e in orig['Left'] if i*16<=e[0]<(i+1)*16]
        notes['Left'].append(left[0])
        patterns=shapes[len(left)-1]
        pitches=h[chord][1]
        for (t,n,d,vol,pan),j in zip(left[1:],patterns[i%len(patterns)]):
            n=pitches[j]
            if n>64:n-=12
            notes['Left'].append((t,n,d,vol*(.90 if j>=2 else 1.02),-.16+.09*j))
        for k,ns in notes.items():
            pcs={n%12 for t,n,*_ in ns if i*16<=t<(i+1)*16}
            assert pcs<={p%12 for p in h[chord][2]},(i,chord,k,pcs)
    for k in ('Strings','Sub'): assert notes[k]==orig[k]
    # In a 252 BPM bar, one compound eighth lasts 7000 samples.
    # 72-77 group these in threes, 78 regroups the same six pulses in pairs.
    beat=16/6
    notes['Melody']=[e for e in notes['Melody'] if e[0]<96]
    notes['Left']=[e for e in notes['Left'] if e[0]<96]
    notes['Sub']=[]
    phrases=[
      [(0,'C5',1.70,1.09),(2,'A4',.62,.87),(3,'C5',1.42,1.04),(5,'A4',.69,.83)],
      [(0,'D5',.87,1.12),(1,'B4',1.38,.91),(3,'G4',1.76,1.03),(5,'B4',.78,.92)],
      [(0,'C5',1.68,1.1),(2,'A4',.70,.84),(3,'E5',.86,1.13),(4,'D5',.72,.78),(5,'C5',.78,.93)],
      [(0,'E5',1.68,1.08),(2,'G5',.77,.93),(3,'E5',2.15,1.11)],
      [(0,'F5',.83,1.13),(1,'D5',.8,.93),(2,'A4',.72,.82),(3,'C5',1.45,1.02),(5,'D5',.7,.96)],
      [(0,'E5',1.28,1.1),(1.5,'C5',.42,.82),(2,'A4',.78,.94),(3,'G4',.85,.93),(4,'A4',.83,.86),(5,'C5',.8,1.0)],
      [(0,'D5',1.48,1.16),(2,'A4',1.46,1.04),(4,'F4',1.50,1.03)],
      [(0,'B4',1.94,1.05),(2.25,'E4',1.21,.90),(3.75,'G#4',1.39,1.07)]]
    for i,row in enumerate(phrases):
        b=6+i; start=16*b
        chord=songs['B'][b][0]
        bass,arp,pad,sub=h[chord]
        for t,s,d,vol in row:
            n=note(s)
            if t==0: assert n%12 in {p%12 for p in pad}
            notes['Melody'].append((start+t*beat,n,d*beat,vol,.045))
        def left(t,n,d,vel):
            notes['Left'].append((start+t*beat,n,d*beat,vel,-.19 if n<52 else -.085))
        if i<6:
            left(0,bass,2.55,.84)
            left(1,arp[2],.82,.47)
            left(1,arp[0],.75,.38)
            left(2,arp[1],.65,.38)
            left(3,arp[0],1.76,.71)
            left(4,arp[2],.9,.52)
            left(4,arp[1],.8,.38)
            if i!=3:left(5,arp[1 if i%2 else 0],.65,.44)
            else:left(5,arp[0],.74,.54)
            if i in [2,4,5]:left(4.5,arp[3],.39,.32)
            pulses=[(0,2.66,1),(3,2.36,.84)]
        elif i==6:
            for t,n in [(0,bass),(2,arp[0]),(4,arp[1])]:
                left(t,n,1.56,.79)
                left(t+1,arp[2],.66,.47)
            pulses=[(0,1.8,1),(2,1.6,.83),(4,1.74,.9)]
        else:
            for t,n,d,vel in [(0,bass,4.2,.88),(.75,arp[2],.58,.47),(1.5,arp[0],.62,.54),(2.25,arp[3],.63,.47),(3,arp[1],1.05,.62),(3.75,arp[0],.8,.45)]:
                left(t,n,d,vel)
            pulses=[(0,4.83,1)]
        for t,d,vel in pulses:notes['Sub'].append((start+t*beat,sub,d*beat,vel*min(.88,.50+.085*i),0))
    for k,ns in notes.items():
        assert all(t+d<=224 and d>0 for t,n,d,vel,p in ns)
        ns.sort()
    c.save_midi(notes,'B')
    (delivery/'V17B_Bridge_252BPM.mid').replace(delivery/'V20_Bridge_252BPM.mid')
    c.synth(notes,'B')

def recut(x):
    # Use the existing break's kick, snare and top slices. Preserve pitch.
    original=x[72*bar:80*bar].copy()
    y=np.zeros_like(original)
    for i in range(8):
        if i==7:
            y[i*bar:]=original[i*bar:]
            break
        if i==6:
            hits=[(0,0,1.1),(1,2,.7),(2,4,1.1),(3,6,.7),(4,12,1.15),(5,14,.77)]
        else:
            hits=[(0,0,1.05),(1,2,.67),(2,6,.81),(3,4,1.14),(4,10,.63),(5,14,.8)]
            if i in (1,3,5):hits.append((5.5,12,.64))
            if i in (4,5):hits.extend([(.5,1,.52),(2.5,9,.68),(4.5,8,.57)])
        for pos,sl,amp in hits:
            a=i*bar+sl*step
            b=i*bar+round(pos*bar/6)
            n=min(2*step,(i+1)*bar-b)
            sample=original[a:a+n].copy()
            sample[:55]*=np.linspace(0,1,55)[:,None]
            sample[-680:]*=np.linspace(1,0,680)[:,None]
            y[b:b+n]+=sample*amp
        part=slice(i*bar,(i+1)*bar)
        y[part]*=min(1.5,np.sqrt(np.mean(original[part]**2)/np.mean(y[part]**2)))
    x[72*bar:80*bar]=y

