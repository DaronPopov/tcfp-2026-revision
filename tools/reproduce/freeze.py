import os,sys,json,csv,hashlib,stat,subprocess
from pathlib import Path as P
os.environ.update(GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1')
base=P('research/archive')
def digest(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def git(p,cmd):
 return subprocess.check_output(['git','-c','core.fsmonitor=false','-C',p,*cmd.split()],text=True)
def repo(p):
 cmds=['rev-parse HEAD','status --porcelain=v1 -buall --ignored','remote -v','show-ref --head','worktree list --porcelain','submodule status','log --all --format=%H%x09%as%x09%an%x09%s','ls-files -s']
 return {c:git(p,c) for c in cmds}
def role(s):
 if '.git' in s.parts:return 'git'
 if s.suffix in ('.dcp','.sdf','.drat','.cnf','.aag','.vcd','.wdb'):return 'generated-proof-or-device'
 if s.suffix in ('.lean','.v','.sv','.xdc','.tcl','.cpp','.hpp','.h','.py','.sh','.sby','.eqy'):return 'source'
 if s.suffix in ('.log','.rpt','.csv','.sat','.gz','.trace'):return 'measurement'
 if any(x in s.parts for x in ('fixtures','traces','counterexamples')):return 'vector'
 if 'build' in s.parts or '.lake' in s.parts:return 'generated-or-dependency'
 return 'record'
def freeze(dest):
 dest.mkdir(exist_ok=True,parents=True)
 for label,root in json.loads((base/'roots.json').read_text()).items():
  p=P(root)
  repos={}
  with (dest/(label+'.csv')).open('w') as out:
   w=csv.writer(out)
   w.writerow('id original relative type size sha256 target mode uid gid mtime_ns role generation git'.split())
   for d,dirs,files in os.walk(p,onerror=lambda e:sys.exit(str(e))):
    dirs.sort()
    path=P(d)
    if (path/'.git').exists():repos[str(path)]=repo(path)
    rev=next((repos[str(x)]['rev-parse HEAD'].strip() for x in [path,*path.parents] if str(x) in repos),'snapshot')
    for f in ([p] if path==p else [])+[path/x for x in sorted(dirs+files)]:
     t=f.lstat(); s=f.relative_to(p)
     typ='link' if f.is_symlink() else 'dir' if f.is_dir() else 'file' if f.is_file() else 'special'
     r=role(s)
     gen='generated-retain' if r.startswith('generated') or r=='measurement' else 'unknown-retain'
     w.writerow([label,f,s,typ,t.st_size,digest(f) if typ=='file' else '',os.readlink(f) if typ=='link' else '',oct(stat.S_IMODE(t.st_mode)),t.st_uid,t.st_gid,t.st_mtime_ns,r,gen,rev])
  (dest/(label+'.git.json')).write_text(json.dumps(repos,indent=2,sort_keys=True))
  print(label,digest(dest/(label+'.csv')),flush=True)
if __name__=='__main__':
 import tempfile
 if sys.argv[1:]==['init']:
  assert not (base/'freeze').exists()
  freeze(base/'freeze')
 else:
  with tempfile.TemporaryDirectory() as temp:
   freeze(P(temp))
   for f in (base/'freeze').iterdir():
    if digest(f)!=digest(P(temp)/f.name):sys.exit('drift '+str(f))
  print('All protected bytes, paths, metadata and Git records match')
