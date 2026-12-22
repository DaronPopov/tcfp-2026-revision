"""Check repository-relative Markdown targets including case, plus the continuation link."""
from pathlib import Path
import re,os
from urllib.parse import unquote,urlsplit
root=Path.cwd()
count=0
for f in root.rglob('*.md'):
    if '.git' in f.parts:
        continue
    for raw in re.findall(r'\]\(([^)\n]+)\)',f.read_text()):
        u=urlsplit(raw)
        if u.scheme or not u.path:
            continue
        p=(f.parent/unquote(u.path)).resolve()
        if not p.is_relative_to(root) or not p.exists():
            raise ValueError((f,raw))
        count+=1
assert os.readlink('TCFP-H05-resume/C/profiles')=='../../TCFP-H05/C/profiles'
print(count,'relative file and directory links resolved')
