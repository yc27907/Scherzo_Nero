"""Check the public project. Optionally rebuild the master from cached music tracks."""
import argparse
from pathlib import Path
import sys
import tempfile
import shutil
from check_files import sha

here = Path(__file__).resolve().parent
root = here.parent
music = root / '01_Music'
private_inputs = (
    '04_Assets/PRISM_PANIC_V10_HYPERDRIVE/FactoryPacks/',
    '04_Assets/PRISM_PANIC_V10_HYPERDRIVE/samples/',
    '04_Assets/Original_Music_Scripts.zip',
)

def verify():
    entries = (here/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    checked = 0
    for row in entries:
        digest, name = row.split('  ', 1)
        if name.startswith(private_inputs):
            continue
        f = (root/name).resolve()
        if not f.is_relative_to(root) or not f.is_file() or sha(f) != digest:
            raise SystemExit(f'Check failed: {name}. Run git lfs pull and verify any local edits.')
        checked += 1
    print(f'{checked} original public files checked. Manifest and GitHub helpers excluded.', flush=True)

def rebuild():
    def no_sample_libraries(event, args):
        if event == 'open' and isinstance(args[0], str):
            p = Path(args[0])
            if p.suffix.lower() in {'.wav', '.ogg', '.mid', '.flp', '.mp3', '.npy'}:
                absolute = p.resolve()
                if not absolute.is_relative_to(root) or absolute.relative_to(root).as_posix().startswith(private_inputs):
                    raise FileNotFoundError('Public build requested an external input: ' + str(p))
    sys.addaudithook(no_sample_libraries)
    with tempfile.TemporaryDirectory(dir=root, prefix='Check_') as work:
        staging = Path(work).resolve()
        assert staging.parent == root and staging.name.startswith('Check_')
        shutil.copytree(music/'src', staging/'src')
        sys.path.insert(0, str(staging/'src'))
        from render import build, export
        from recover import get_score, export_midi
        import mix21
        assert mix21.project == staging
        score = get_score()
        for solo in (False, True):
            export_midi(score, solo)
        for part in ('Piano', 'Halo', 'Sub'):
            name = f'B_{part}.wav'
            shutil.copyfile(music/'work'/name, staging/'work'/name)
        build()
        export('B')
        for name in ('Pattern183_Piano.mid', 'V21_Bridge_252BPM.mid', '33_V21_HYPERDRIVE.wav'):
            if sha(music/'Delivery'/name) != sha(staging/'Delivery'/name):
                raise SystemExit(f'Different result: {name}')
            print('MATCH',name,flush=True)
        if sha(staging/'Delivery/33_V21_HYPERDRIVE.wav') != sha(root/'02_MV/media/Scherzo_Nero.wav'):
            raise SystemExit('MV soundtrack differs from the rebuilt master')
        print('The rebuilt WAV and the MV source WAV match.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='Also reproduce both MIDI files and the master WAV in a temporary directory.')
    args = parser.parse_args()
    verify()
    if args.rebuild:
        rebuild()
