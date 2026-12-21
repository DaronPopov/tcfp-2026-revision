import pymupdf as fitz,re,sys
from pathlib import Path as P
from PIL import Image
a,b=map(P,sys.argv[1:])
for p in sorted(a.glob('TCFP*.pdf')):
 q=b/p.name
 x,y=fitz.open(p),fitz.open(q)
 assert all(page.get_pixmap(matrix=fitz.Matrix(1.65,1.65)).digest==y[page.number].get_pixmap(matrix=fitz.Matrix(1.65,1.65)).digest for page in x)
 strip=lambda f:re.sub(rb"/ID *\[ *<[A-F0-9]{32}> *<[A-F0-9]{32}> *\]",b"",f.read_bytes())
 assert strip(p)==strip(q)
 delta=[i for i,(u,v) in enumerate(zip(p.read_bytes(),q.read_bytes())) if u!=v]
 print(p.name,'all pixels identical, only trailer ID differs, differing bytes',len(delta),'first difference from end',len(p.read_bytes())-delta[0] if delta else 0)
for t in a.glob('sheet*.png'):
 Image.open(t).resize((856,902)).save(a/('mini'+t.name))
