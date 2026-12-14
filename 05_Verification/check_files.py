"""Read-only integrity check for the archived release and project inputs."""
from pathlib import Path
import hashlib, sys
here=Path(__file__).resolve().parent
root=here.parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify():
    entries=(here/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    bad=[]
    for row in entries:
        checksum,name=row.split('  ',1)
        path=(root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file() or sha(path)!=checksum:
            bad.append(name)
    for name in bad:print('Missing or changed:',name)
    print(f'{len(entries)-len(bad)} / {len(entries)} files match')
    return int(bool(bad))
if __name__=='__main__':sys.exit(verify())
