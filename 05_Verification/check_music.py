"""Check the copied FLP, rebuild the V21 music in isolation and compare its WAV."""
from pathlib import Path
import shutil, sys, tempfile, hashlib, json, os
root=Path(__file__).resolve().parents[1]
music=root/'01_Music'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def audit(event,args):
    if event!='open' or not isinstance(args[0],str):return
    p=Path(args[0])
    if p.suffix.lower() in {'.wav','.ogg','.mid','.flp','.mp3','.npy'} and not p.resolve().is_relative_to(root):
        raise FileNotFoundError(f'Audio source outside project: {p}')
sys.addaudithook(audit)
with tempfile.TemporaryDirectory(dir=root,prefix='Check_') as work:
    staging=Path(work).resolve()
    assert staging.parent==root and staging.name.startswith('Check_')
    shutil.copytree(music/'src',staging/'src')
    sys.path.insert(0,str(staging/'src'))
    from extract import readfl, edited
    from render import render_score, build, export
    import mix21 as m, soundfile as sf
    assert m.project==staging
    native=readfl(edited)
    assert native==readfl(root/'03_FL_Studio'/'Portable'/'Scherzo_Nero_Pattern183.flp')
    assert [list(x) for x in native[1][183]]==json.loads((music/'work'/'pattern183.json').read_text())
    render_score()
    print('Pattern 183 and the three newly generated instrument tracks are ready.',flush=True)
    def save_stems(stems):
        folder=music/'Stems'
        folder.mkdir(exist_ok=True)
        for i,k in enumerate(m.tracks+[m.TR],1):
            p=folder/f'{i:02d}_{k}.wav'
            if not p.exists():sf.write(p,stems[k],m.sr,subtype='FLOAT')
            assert (sf.read(p,dtype='float32')[0]==stems[k]).all()
        print('Checked 18 pre-master source tracks.',flush=True)
    build(save_stems if '--save-stems' in sys.argv else None)
    export('B')
    for p in sorted((music/'Delivery').glob('*')):
        if p.suffix.lower() not in {'.wav','.mid','.mp3'}:continue
        result=staging/'Delivery'/p.name
        same=digest(p)==digest(result)
        print(p.name,'MATCH' if same else 'DIFFERENT',digest(result),flush=True)
        if p.suffix.lower() in {'.wav','.mid'}:
            assert same,p.name
    assert digest(music/'Delivery'/'33_V21_HYPERDRIVE.wav')==digest(root/'02_MV'/'media'/'Scherzo_Nero.wav')
    print('V21 release and MV source WAV match.')
