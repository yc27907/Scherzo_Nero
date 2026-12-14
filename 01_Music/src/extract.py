from pathlib import Path
from collections import Counter,defaultdict
import struct
src=Path(__file__).resolve().parents[2]/'03_FL_Studio'/'Original'
edited=src/'final_harmonious_HYPERDRIVE.flp'
backup=src/'Before_Pattern183.flp'
def readfl(path):
    data=path.read_bytes()
    assert data[:4]==b'FLhd' and data[14:18]==b'FLdt'
    ppq=int.from_bytes(data[12:14],'little')
    i=22; patterns=defaultdict(list);names={};channels={}; placements=[];p=cid=None
    while i<len(data):
        e=data[i];i+=1
        if e<192:n=1<<(e//64)
        else:
            n=0;shift=0
            while True:
                x=data[i];i+=1;n|=(x&127)<<shift;shift+=7
                if x<128:break
        d=data[i:i+n];i+=n
        if e==65:p=int.from_bytes(d,'little')
        if e==64:cid=int.from_bytes(d,'little')
        if e==193:names[p]=d.decode('utf-16le','ignore').rstrip(chr(0))
        if e==203:channels[cid]=d.decode('utf-16le','ignore').rstrip(chr(0))
        if e==224:
            for pos,flags,ch,dur,key,grp,fp,sp,rel,color,pan,vel,a,b in struct.iter_unpack('<IHHIHH8B',d):
                patterns[p].append((pos,ch,dur,key,vel,pan,fp))
        if e==233:
            for off in range(0,n,60):
                pos,base,item,dur,track=struct.unpack_from('<IHHIH',d,off)
                if item>base:placements.append((item-base,pos,dur,track,struct.unpack_from('<ii',d,off+24)))
    return ppq,patterns,names,channels,placements
if __name__=='__main__':
    x,a,_,_,pa=readfl(backup)
    y,b,n,c,pb=readfl(edited)
    print(x,y,len(a),len(b),len(pa),len(pb))
    print(c)
    print('new clips',Counter(pb)-Counter(pa),'removed',Counter(pa)-Counter(pb))
    for i in sorted(set(a)|set(b)):
        old=Counter(a[i])-Counter(b[i]);new=Counter(b[i])-Counter(a[i])
        print(i,n.get(i),[round(pos/384,2) for id,pos,*_ in pb if id==i],len(b[i]),'removed',Counter(k[1] for k in old),'added',Counter(k[1] for k in new))
        if new or old:print('old',sorted(old)[:3],sorted(old)[-2:],'new',sorted(new)[:4],sorted(new)[-2:])
