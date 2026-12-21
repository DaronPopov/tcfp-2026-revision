from integrity import *
import re
m=P('manifests')
with (m/'paths.csv').open('w') as out:
 w=csv.writer(out);w.writerow(['root','relative','line','kind','value'])
 for k,r in roots.items():
  for x in csv.DictReader(open('research/archive/freeze/'+k+'.csv')):
   p=P(x['original'])
   if x['type']=='link':w.writerow([k,x['relative'],0,'link',x['target']]);continue
   if x['type']!='file':continue
   if re.match(r'^(license|copying|notice|copyright)(\.|$)',p.name,re.I):w.writerow([k,x['relative'],0,'rights',x['sha256']])
   if '/.git/' in str(p):continue
   if 110<=int(x['size'])<=1024 and p.read_bytes().startswith(b'version https://git-lfs.github.com/spec/'):w.writerow([k,x['relative'],0,'LFS',x['sha256']])
   if not k.startswith('NER') and k!='archive':continue
   if p.suffix not in ('.md','.tcl','.json','.sh','.py','.v','.sv','.hpp','.h','.cpp','.cmake','.ps1','.lean','.toml','.sby','.eqy') and p.name not in ('Makefile','CMakeLists.txt'):continue
   for i,line in enumerate(p.open(errors='replace'),1):
    for t in re.findall(r'''(?:[A-Za-z]:\\|/(?:home|tmp|opt|usr|mnt|var|bin)/|\$HOME/|~/|\.\./)[^\s"'<>]+''',line):w.writerow([k,x['relative'],i,'external or relative',t[:350]])
