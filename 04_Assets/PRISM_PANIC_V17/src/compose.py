from check import *
import mido
from scipy import signal
from functools import lru_cache
from mix_master_v10 import add_space
delivery=folder/'Delivery'
tmp=folder/'work'

v.CACHE=v.OUT_V14=v.OUT_LISTEN=tmp

# b=66..79. The 6+6+4 rhythm answers the entrance of the theme at 80.
songs={
'A':[
 ('Dm','0:D5 6:F5 8:A5 12:F5'),
 ('Em','0:E5 6:B4 12:G4'),
 ('Am','0:A4 6:B4 12:C5'),
 ('G','0:D5 8:B4 12:G4'),
 ('F','0:A4 6:C5 12:F5'),
 ('Em','0:E5 8:B4 12:G4'),
 ('F','0:A4 6:C5 12:F5'),
 ('G','0:G5 8:D5 12:B4'),
 ('Am','0:C5 6:E5 12:A5'),
 ('Em','0:G5 6:E5 12:B4'),
 ('Dm','0:D5 6:F5 8:A5 12:F5'),
 ('F','0:C5 6:A4 8:C5 12:F5'),
 ('G','0:D5 6:B4 8:G4 12:B4'),
 ('Em','0:E5 6:B4 10:G4')],
'B':[
 ('Dm','0:D5 6:F5 8:A5 12:F5 14:D5'),
 ('E','0:E5 6:G#5 8:B5 12:G#5'),
 ('Am','0:A5 6:E5 12:C5'),
 ('C','0:G5 6:E5 8:C5 12:G4'),
 ('F','0:A4 6:C5 8:F5 12:A5'),
 ('G','0:G5 6:D5 8:B4 12:G4'),
 ('F','0:A4 6:C5 12:F5'),
 ('G','0:B4 6:D5 12:G5'),
 ('Am','0:C5 6:E5 12:A5'),
 ('C','0:G5 6:E5 8:G5 12:C6'),
 ('Dm','0:A5 6:F5 8:D5 12:F5'),
 ('Am','0:E5 6:C5 8:A4 12:C5'),
 ('Dm','0:D5 6:A4 8:F4 12:A4'),
 ('E','0:B4 6:E4 10:G#4')]}
# Piano bass, broken chord, low string voices, sub
h={
'Dm':(38,[45,50,53,57,62],[53,57,62],38),
'Em':(40,[47,52,55,59,64],[52,55,59],40),
'E':(40,[47,52,56,59,64],[52,56,59],40),
'Am':(45,[52,57,60,64,69],[52,57,60],33),
'C':(48,[55,60,64,67,72],[52,55,60],36),
'G':(43,[50,55,59,62,67],[50,55,59],31),
'F':(41,[48,53,57,60,65],[53,57,60],29)}
def note(s):return 12*(int(s[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[s[0]]+('#' in s)
def score(key):
    notes={k:[] for k in ('Melody','Left','Strings','Sub')}
    for bar_i,(name,mel) in enumerate(songs[key]):
        bass,arp,pad,sub=h[name]
        def add(k,t,n,d,vel,pan=0):
            assert n%12 in {p%12 for p in pad} or (key=='A' and bar_i==2 and n==71)
            notes[k].append((bar_i*16+t,n,d,vel,pan))
        line=[(float(p.split(':')[0]),note(p.split(':')[1])) for p in mel.split()]
        for j,(t,n) in enumerate(line):
            d=(line[j+1][0] if j+1<len(line) else 16)-t
            vel=(1.12 if t==0 else .9 if t in (6,14) else 1.02)*[.99,.95,.96,.95,1,.93,1,1.01,1.08,1.04,1.09,1.07,1.05,1.01][bar_i]
            add('Melody',t+(.07 if t==6 else 0),n,d-(.48 if d>=4 else .24)-(1.15 if bar_i==13 and j==2 else 0),vel,.045)
        add('Left',0,bass,13.6,.83,-.21)
        # A single moving inner line. Under the passing B use only the open A/E fifth.
        grid=[(2,0),(4,1),(6,2),(8,3),(10,2),(12,1),(14,0)]
        if bar_i in [1,5]: grid=[(2,0),(4,1),(6,2),(8,3),(12,1)]
        if bar_i>=6:
            grid=[(1.9,0),(4,1),(6,2),(8,3),(10,1),(12,2),(14,0)]
            if key=='B' and bar_i>=8:
                grid=[(1,0),(2,1),(3,2),(4,3),(6,2),(8,1),(9,2),(10,3),(11,2),(12,1),(14,0)]
        if bar_i==13:grid=[(2,0),(4,1),(6,2),(8,3),(10,1)]
        for j,(t,i) in enumerate(grid):
            n=arp[i]
            if key=='A' and bar_i==2 and n==60:n=57
            if n>=min(nn for _,nn in line)-1 and i>0:n=arp[i-1]
            d=(grid[j+1][0] if j+1<len(grid) else min(t+2,16))-t
            add('Left',t+.06,n,d*.93,(.55 if t%4==0 else .42)*(1+.022*bar_i),-.16+.09*i)
        for j,n in enumerate(pad):
            if key=='A' and bar_i==2 and n==60:continue
            gain=(.71 if key=='A' else .84)+.027*bar_i
            add('Strings',0,n,14.7,gain,[-.55,.34,.52][j])
        if bar_i>=6:add('Sub',0,sub,14.9,min(.88,.48+.085*(bar_i-6)))
    return notes

def save_midi(notes,key):
    mf=mido.MidiFile(ticks_per_beat=960)
    for ch,(k,ns) in enumerate(notes.items()):
        tr=mido.MidiTrack();mf.tracks.append(tr)
        tr.append(mido.MetaMessage('track_name',name=k))
        if ch==0:tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(252)))
        tr.append(mido.Message('program_change',channel=ch,program=[0,0,48,38][ch]))
        msgs=[]
        for t,n,d,vel,pan in ns:msgs.extend([(round(t*240),1,n,round(vel*97)),(round((t+d)*240),0,n,0)])
        last=0
        for t,on,n,vel in sorted(msgs):
            tr.append(mido.Message('note_on' if on else 'note_off',note=n,velocity=vel,time=t-last,channel=ch))
            last=t
        tr.append(mido.MetaMessage('end_of_track',time=14*16*240-last))
    mf.save(delivery/f'V17{key}_Bridge_252BPM.mid')

def synth(notes,key):
    parts={k:np.zeros((16*bar,2),'f') for k in [G,A,U]}
    for role,ns in notes.items():
        for t,n,d,vel,pan in ns:
            i=round(t*step); length=d*step/sr
            if role=='Strings':
                # MIXO ensemble samples sound an octave above their mapping.
                y=sy.render_strings(n-12,length,'strings').copy()
                k=A;release=.165
            elif role=='Sub':
                y=sy.render_sub(n,length).copy();k=U;release=.028
            else:
                k=G
                y=sy.render_piano(n,length,'soft').copy()
                release=.235 if role=='Melody' else .16
                if role=='Melody' and t>=96:vel*=1.08
            # Dampen each voice before the next chord. Leave room for the hall return.
            end=min(len(y),round((length+release)*sr),round((16-t%16)*step)+round(.021*sr))
            y=y[:end]
            tail=min(end//2,round(release*sr))
            y[-tail:]*=(.5+.5*np.cos(np.linspace(0,np.pi,tail)))[:,None]
            parts[k][i:i+end]+=y*vel*np.sqrt([1-pan,1+pan])
    for k,x in parts.items():
        if k in (G,A):
            if k==G:
                x=sy.tilt(sy.tilt(x,260,.85,1.1),2900,.9,1.15)
            else:
                x=sy.tilt(x,1950,1.10,-2.2)
            mid=x.mean(1)
            side=sy.hp(x[:,0]-mid,220,2)*(1.21 if k==G else 1.24)
            x=np.column_stack([mid+side,mid-side]).astype('f')
            x=add_space(x,.205 if k==G else .18,1.28 if k==G else 1.42,.022 if k==G else 0)
        else:
            lo=sy.filt(x.mean(1),130,'lowpass',2)
            x=np.column_stack([lo,lo])+sy.bp(x,130,1500,2)*1.15
        sf.write(tmp/f'{key}_{k}.wav',x,sr,subtype='FLOAT')
if __name__=='__main__':
    for key in songs:
        notes=score(key)
        save_midi(notes,key)
        synth(notes,key)
        print('Rendered',key,flush=True)
