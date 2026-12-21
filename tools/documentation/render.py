import csv,json,textwrap,re,collections
from pathlib import Path as P
D=P('formal/registry')
T=P('docs/publications')
reg={x['name']:x for x in json.loads((D/'declarations06.json').read_text())}
th=[x for x in reg.values() if x['kind']=='theorem']
def source(n):
 x=reg[n]
 return {k:x[k] for k in ('id','name','sourceHash','declarationHash','statementHash','type','assumptions','status')}
mapping={x['equation']:dict(authority=[source(x['name'])],notation=x['type'],review='checked pretty print, whitespace folded in atlas') for x in th}
rules=[
('A1','MAC.mul MAC.add MAC.clip MAC.clipping',r'd(x\otimes y)=S(\lfloor d(x)d(y)/U\rfloor),\qquad d(x\oplus y)=S(d(x)+d(y))','decoded definitions, positive scale gives floor'),
('M1','Ideal.expand Ideal.affine',r'F^n(x)=A^n(x)+\sum_{i=0}^{n-1} A^i(b)','iterate exponents, empty sum at zero'),
('M2','Ideal.forget',r'(\forall y,z,\ F^n(y)=F^n(z))\iff(\forall y,\ A^n(y)=0)','variables fixed as in M1'),
('M3','Ideal.certificate',r'f^n(u)\longrightarrow p,\qquad d_X(u,p)\leq d_X(u,f(u))/(1-q)','two conclusions under contraction, unique fixed point stated in prose'),
('M4','accumulation',r'E(t)\le q^t E(0)+\varepsilon\,\frac{1-q^t}{1-q}','upper bound conclusion under stated recurrence'),
('M5','MAC.halve MAC.halfFixed',r'd(Hx)=\lfloor d(x)/2\rfloor,\qquad Hx=x\iff d(x)\in\{-1,0\}','H fixes second multiplier operand at raw 32768'),
('P1','Scan.cut Scan.link',r'(G_b x)_{0,c}=b_{0,c},\quad (G_b x)_{r+1,c}=x_{r,c}\oplus b_{r+1,c}\quad(0\le r<6)','finite indices avoid modular wrap'),
('P2','Scan.scan Scan.spec Prefix.total',r'(G_b^7x)_{r,c}=y_{r,c},\quad y_{0,c}=b_{0,c},\quad y_{r+1,c}=y_{r,c}\oplus b_{r+1,c}','unfold specification through valid rows'),
('P3','Scan.exact',r'd((G_b^7x)_{r,c})=\sum_{i=0}^r d(b_{i,c})','requires all partial sums through r to fit'),
('P4','Slot.endToEnd Slot.duration Slot.block Slot.completes',r'7(21+20+20)+20\cdot4=507=4138-3631','derived timing, COMMAND_TRACE.csv, issue to done'),
('V1','Slot.endToEnd',r'507\cdot11.765\,\mathrm{ns}=5964.855\,\mathrm{ns}','derived illustration with XDC period, no board measurement'),
('C1','Scan.spec Prefix.total',r'(-24)\oplus(-17)=-41','example on signed raw readings from prefix17.hex, column zero')]
math=[]
for k,n,f,reason in rules:
 mapping[k]=dict(authority=[source(j) for j in n.split()],notation=f,review=reason)
 math.append(r'\expandafter\def\csname math'+k+r'\endcsname{\begin{equation}'+f+r'\tag{'+k+r'}\label{'+k+r'}\end{equation}}')
(T/'math.tex').write_text('\n'.join(math))
(D/'equations.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=1,sort_keys=True))
def escape(s):return re.sub(r'([&_#%{}$])',r'\\\1',s).replace("^",r"\textasciicircum{}")
s=[r'''\input{style}
\def\code{TCFP-TR-002 / Atlas A}
\begin{document}
\opening{Formal statement atlas}{All 54 audited NER-06 theorem types, arranged by Lean name. The proofs concern specific mathematical objects. No theorem imports Verilog or asserts physical behavior.}
\parthead{Reading a record}
The statement includes its binders, including implicit arguments in braces and instance parameters in brackets. Line breaks and spaces are editorial. The explanation is a reading aid. The name prefixed by THM with dots changed to hyphens is its permanent ID. The corresponding L key indexes the exact statement. TR numbers point to the related report. Direct dependencies use the same name convention. The registry distinguishes generated constants and external lemmas.
\gloss
\lead{Trust.} P denotes propext, C denotes Classical.choice and Q denotes Quot.sound. A dash indicates no recorded axioms. Each entry shows its transitive subset. The header hash is the first twelve digits of the source declaration digest. Full digests, raw source and proof dependencies are available in the registry \cite{formal}.
\begin{center}\begin{tabular}{lrr}
\toprule Family & Theorems & First page\\\midrule''']
for fam,count in sorted(collections.Counter(x['family'] for x in th).items()):
 j=next(i for i,x in enumerate(th) if x['family']==fam)
 s.append(fam+' & '+str(count)+r' & \pageref{th'+str(j)+r'}\\')
s.append(r'''\bottomrule\end{tabular}\end{center}
All 29 NER-05 theorem names recur with equal printed types. Only the earlier MAC.extend uses Lean.ofReduceBool. Compare overlap.csv and declarations05.json for the earlier audit. The count here excludes Mathlib, compiler auxiliaries and the 51 named model or executable declarations \cite{src}.
\input{refs}''')
for j,x in enumerate(th):
 if j%3==0:s.append(r'\newpage')
 name=x['name'];trust=' '.join({'propext':'P','Classical.choice':'C','Quot.sound':'Q'}[a] for a in x['axioms']) or '---'
 s.append(r'\phantomsection\label{th%d}\pdfbookmark[1]{%s}{t%d}'%(j,name,j)+r'\noindent{\large\color{ink}\sffamily\bfseries '+x['id']+r'}\hfill{\small\color{sea}'+trust+r'}\par')
 s.append(r'{\small '+x['explanation']+r'\par}')
 lines=textwrap.wrap(' '.join(x['type'].split()),width=75,break_long_words=False)
 s.append(r'{\logic\fontsize{10.3}{14.2}\selectfont '+r'\\'.join(escape(l) for l in lines)+r'\par}')
 refs=', '.join(k for k,y in mapping.items() if not k.startswith('L-') and any(t['name']==name for t in y['authority']))
 s.append(r'{\small\sffamily\color{sea}'+name+'  /  '+x['module']+'.lean '+str(x['start'])+'  /  '+x['declarationHash'][:12]+'  /  TR-'+x['report']+r'\\'+x['equation']+('   '+refs if refs else '')+r'\\Direct project dependencies: '+(', '.join(t[4:].replace('-','.') for t in x['dependencies']) or 'none')+r'\par}\vspace{5pt}\hrule\vspace{19pt}')
(T/'TCFP-Atlas.tex').write_text('\n'.join(s)+'\n\\end{document}\n')
rows=list(csv.DictReader(open('verification/qualification/COMMAND_TRACE.csv')))
assert len(rows)==21 and int(rows[-1]['done'])-int(rows[0]['issue'])==507
(T/'trace.tex').write_text('\n'.join(' & '.join(r.values())+r'\\' for r in rows))
ops=['T','T','T','401','442','T','442']
a=list(csv.DictReader(open('algorithms/registry/cases.csv')))
assert len(a)==112 and all(r['max_error']=='0' and r['tx']=='792' for r in a)
with (T/'families.tex').open('w') as f:
 for j,r in enumerate(a[:7]):
  assert all({k:v for k,v in q.items() if k!='id'}=={k:v for k,v in r.items() if k!='id'} for q in a[j::7])
  print(' & '.join([r['family'],ops[j]+r' $\times$ '+str(int(r['launches'])//(3 if ops[j]=='T' else 1)),r['launches'],r['span'],r['rx'],'Bounded' if j in (0,3) else 'Sample'])+r'\\',file=f)
