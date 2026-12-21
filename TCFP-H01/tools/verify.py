from pathlib import Path as P
import hashlib,json,re
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=P('hardware/targets/basys3')
p=json.loads((b/'profile.json').read_text())
assert sha(p['bitstream'])==p['sha256']
assert sha(b/'source-closure.json')==p['closure']
for group in [json.loads((b/'source-closure.json').read_text())['hashes'],*json.loads(P('manifests/builds.json').read_text()).values()]:
 for file,h in group.items():assert sha(file)==h,file
a=P('results/before.log').read_text()
assert a in P('results/after.log').read_text()
for file in [P('README.md'),*P('docs').glob('*.md')]:
 for t in re.findall(r'\]\(([^)]+)\)',file.read_text()):
  if not t.startswith('https://'):assert (file.parent/t).exists(),t
print('Baseline, sources, build reports and checkpoints, bitstream and local links verified')
