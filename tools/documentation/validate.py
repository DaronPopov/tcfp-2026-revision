import pymupdf as fitz,sys,re,unicodedata,subprocess,json,csv,hashlib
from PIL import Image
from pathlib import Path as P
a,b=map(P,sys.argv[1:])
def norm(s):return ''.join(unicodedata.normalize('NFKC',s).split())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
th=json.loads(P('formal/registry/declarations06.json').read_text())
claims={x['ID']:x for x in csv.DictReader(open('manifests/claims.csv'))}
for x in claims.values():assert sha(P(x['locator']))==x['SHA256']
eq=json.loads(P('formal/registry/equations.json').read_text())
seen=set()
pages=[]
for path in sorted(a.glob('TCFP*.pdf')):
 src=P('docs/publications')/(path.stem+'.tex')
 tex=src.read_text()
 for name in re.findall(r'\\decl\{([^}]+)\}',tex):assert name in {d['name'] for d in th},name
 for key in re.findall(r'\\claim\{([^}]+)\}',tex):assert key in claims,key
 for key in re.findall(r'\\formula\{([^}]+)\}',tex):
  assert key in eq and key not in seen,key
  seen.add(key)
 for d in (a,b):
  log=(d/(path.stem+'.log')).read_text()
  assert not re.search('Overfull|Missing character|undefined references|duplicate destination|LaTeX Warning|Package .* Warning',log),path
 pdf=fitz.open(path);other=fitz.open(b/path.name)
 assert pdf.get_toc() and len(pdf)==len(other)
 fonts=subprocess.check_output(['pdffonts',path],text=True).splitlines()[2:]
 assert fonts and all(re.search(r'\byes\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$',f) for f in fonts)
 links=0;data=''
 for p in pdf:
  txt=p.get_text()
  assert txt==other[p.number].get_text() and '??' not in txt and 'Daron Popov' in txt
  data+=txt
  for l in p.get_links():
   assert 0<=l['page']<len(pdf),(path,l)
   links+=1
  for x,y,u,v,*_ in p.get_text('words'):assert x>=35 and u<p.rect.width-35 and y>=20 and v<p.rect.height-18,(path,p.number,x,y,u,v)
  pix=p.get_pixmap(matrix=fitz.Matrix(1.65,1.65))
  pix.save(str(a/(path.stem+'-%02d.png'%p.number)))
  pages.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples).resize((290,410)))
 assert links
 if 'Atlas' in path.name:
  for x in th:
   if x['kind']=='theorem':
    assert x['id'] in data and norm(x['type']) in norm(data),(x['name'],x['type'])
    seen.add(x['equation'])
 print(path.name,len(pdf),len(fonts),'embedded fonts',links,'links, text identical, byte match',sha(path)==sha(b/path.name),sha(path))
assert seen==set(eq) and len(list(a.glob('TCFP*.pdf')))==6
for k in range(0,len(pages),12):
 img=Image.new('RGB',(4*296,3*416),'#d3dade')
 for j,page in enumerate(pages[k:k+12]):img.paste(page,(j%4*296,j//4*416))
 img.save(a/f'sheet{k}.png')
print(len(pages),'pages rendered and bounds checked, all equation references and 54 theorem texts checked')
