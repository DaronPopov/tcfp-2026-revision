from pathlib import Path as P
import json,hashlib,csv,re,collections,os
d=P('formal/registry')
old=P(os.getenv('TCFP_HISTORY',P.home()/'tcfp-revision-2026'))
guide=dict(l.split('|') for l in P('tools/documentation/guide.tsv').read_text().splitlines())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def H(v):return hashlib.sha256(v).hexdigest()
def table(p,rows):
 with p.open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def extract(k):
 pkg=old/'NER-05/TCFPFormal' if k=='05' else P('formal/TCFPFormal')
 rev=H(b''.join(p.name.encode()+bytes.fromhex(H(p.read_bytes())) for p in sorted(pkg.iterdir())))
 env={x['name']:x for x in json.loads((d/f'env{k}.json').read_text())}
 aud={}
 for line in P('results/'+('legacy' if k=='05' else 'r01')+'-axioms.txt').read_text().splitlines():
  n,t,*ax=line.replace(',','').split()
  assert n not in aud and sorted(ax)==env[n]['axioms']
  assert set(ax)-{'propext','Classical.choice','Quot.sound'}==({'Lean.ofReduceBool'} if n=='MAC.extend' and k=='05' else set())
  aud[n]=t
 decls={}
 for n,v in env.items():
  if not v.get('range'):continue
  a,b,c,e=v['range'];f=pkg/(v['module']+'.lean')
  src=f.read_text().splitlines()
  if b or n.startswith('_') or '.inst' in n:continue
  name=n.split('.')[-1]
  raw='\n'.join(src[a-1:c-1]+[src[c-1][:e]])
  m=re.search(r'^(theorem|abbrev|def|structure|inductive) '+re.escape(name)+r'\b',raw,re.M)
  if not m:continue
  th=m[1]=='theorem'
  assert th==(n in aud)
  assert 'INTERNAL' not in v['type']
  fam=n.split('.')[0] if '.' in n else 'General'
  tid=('THM-' if th else 'DEF-')+n.replace('.','-')
  report='003' if fam in ('Bounds','Scan','Slot','Other','Prefix') else '002'
  rtl=('Q-PREFIX' if fam in ('Slot','Scan','Prefix') else 'Q-OTHER' if fam=='Other' else 'Q-MAC' if fam=='MAC' else '')
  own=sorted(set(v['uses'])&env.keys()-{n})
  decls[n]=dict(v,id=tid,source=str(f),start=a,end=c,revision=rev,sourceHash=H(f.read_bytes()),declarationHash=H(raw.encode()),raw=raw,
   category=m[1],statementHash=H(v['type'].encode()),family=fam,layer='ideal' if fam in ('Ideal','Ordered') else 'clock abstraction' if fam=='Slot' else 'word/grid' if fam!='General' else 'see quantified type',
   explanation=guide[n] if th else v['doc'] or name,scope='Only the displayed Lean type and its binders. RTL links are contextual.',
   report=report,relatedEvidence=rtl,equation='L-'+n.replace('.','-'),status=('MATH-NATIVE-ASSISTED' if aud[n]=='native' else 'MATH-PROVED') if th else 'DEFINITION',
   external=sorted(set(v['uses'])-env.keys()),localUses=own,assumptions=v['parameters'])
 assert set(aud)=={n for n,x in decls.items() if x['kind']=='theorem'}
 if k=='06':assert set(guide)==set(aud)
 for n,v in decls.items():
  v['dependencies']=[decls[j]['id'] for j in v['localUses'] if j in decls]
  v['auxiliary']=[j for j in v['localUses'] if j not in decls]
 save(d/f'declarations{k}.json',list(decls.values()))
 save(d/f'imports{k}.json',{f.stem:[l[7:] for l in f.read_text().splitlines() if l.startswith('import ')] for f in sorted(pkg.glob('*.lean'))})
 print(k,rev,len(env),len(decls),collections.Counter(v['status'] for v in decls.values()))
 return decls
a=extract('05');b=extract('06')
overlap=[]
for n,v in a.items():
 if v['kind']!='theorem':continue
 assert b[n]['type']==v['type']
 overlap.append(dict(name=n,statementSHA=v['statementHash'],before=v['status'],after=b[n]['status'],sameProofSource=v['declarationHash']==b[n]['declarationHash']))
table(d/'overlap.csv',overlap)
table(d/'index.csv',[{k:v[k] for k in 'id name category source start end declarationHash status report equation'.split()} for v in b.values()])
table(d/'graph.csv',[dict(source=v['id'],dependency=j) for v in b.values() for j in v['dependencies']])
(d/'statements.txt').write_text('\n\n'.join(v['id']+'\n'+v['type'] for v in b.values()))
print('theorems carried',len(overlap))
