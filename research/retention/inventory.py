"""Offline R02 tree inventory. Identifiers are paths and Git blob IDs, not mtimes."""
import csv,hashlib,os,re,sys,json,collections
from pathlib import Path as P
from subprocess import check_output
from tempfile import TemporaryDirectory

REV='a1a579b1706ea24da77a3a01c4d69e9df93b2bc7'
out=P(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
def classify(name,data):
    if not data:
        return 'sealed-empty'
    if name.endswith(('.sha256','.bit','.jsonl','.bin')) or '/physical/' in name:
        return 'evidence'
    if name.endswith(('.md','.tex','.cff')):
        return 'document'
    if name.startswith('algorithms/numerical/'):
        return 'evaluation-evidence'
    if name.startswith('algorithms/registry/'):
        return 'provenance'
    if name.startswith('algorithms/studies/'):
        return 'fixture-or-check'
    if name.startswith('TCFP-H'):
        return 'historical-delivery'
    if name.startswith(('manifests/','research/archive/','formal/registry/')):
        return 'provenance'
    if name.startswith('results/') or name.endswith(('.log','.trace','.rpt')):
        return 'evidence'
    if name.startswith(('algorithms/programs/','verification/','software/emulator/tests/')):
        return 'fixture-or-check'
    if name.endswith(('.pdf','.svg','.png')):
        return 'derived'
    if name.startswith(('software/','hardware/','formal/','architecture/','tools/','third_party/')):
        return 'source-or-contract'
    return 'unknown'

def git(*args):
    return check_output(['git',*args])

records={}
refs=collections.defaultdict(set)
groups=collections.defaultdict(list)
mentions=collections.defaultdict(set)
with TemporaryDirectory() as tmp:
    import tarfile,io
    with tarfile.open(fileobj=io.BytesIO(git('archive',REV))) as archive:
        archive.extractall(tmp,filter='data')
    root=P(tmp)
    paths={s.split('\t')[1]:s.split()[2] for s in git('ls-tree','-r',REV).decode().splitlines()}
    for name,blob in paths.items():
        f=root/name
        data=os.readlink(f).encode() if f.is_symlink() else f.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==blob
        role='relative-link' if f.is_symlink() else classify(name,data)
        records[name]=[len(data),hashlib.sha256(data).hexdigest(),blob,role]
        groups[blob].append(name)
        if b'\0' in data:
            continue
        # Literal path tokens and Markdown targets only. Dynamic uses need manual review.
        for word in set(re.findall(rb'[.\w/-]+/[.\w/-]+',data)):
            s=word.decode().rstrip('.')
            aliases=[s,os.path.normpath(os.path.join(os.path.dirname(name),s)),
                     os.path.normpath(os.path.join(name.split('/')[0],s))]
            match=re.match(r'/home/[^/]+/(TCFP.*)',s)
            if match:
                aliases.append(match[1].removeprefix('TCFP/'))
            for p in aliases:
                if p in paths and p!=name:
                    refs[p].add(name)
        for v in set(re.findall(rb'TCFP-H0[1-5](?:-resume)?',data)):
            mentions[v.decode()].add(name)
    for name in paths:
        if name!='manifests/R02.sha256' and not (root/name).is_symlink():
            refs[name].add('manifests/R02.sha256')

def table(name,columns,rows):
    with (out/name).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)
table('tree.csv','path bytes sha256 blob role copies incoming authority action restore',
      ([n,*r,len(groups[r[2]]),len(refs[n]),'R02','keep','git-archive'] for n,r in records.items()))
table('references.csv','source target',([s,t] for t in sorted(refs) for s in sorted(refs[t])))
table('locations.csv','dependency literal_user',([t,s] for t in sorted(mentions) for s in sorted(mentions[t])))
print('entries',len(records),'bytes',sum(v[0] for v in records.values()),'distinct blobs',len(groups))
print('duplicate groups',sum(len(v)>1 for v in groups.values()),'empty',sum(v[0]==0 for v in records.values()))
print('literal users', {k:len(v) for k,v in sorted(mentions.items())})
print('roles',collections.Counter(v[3] for v in records.values()))
