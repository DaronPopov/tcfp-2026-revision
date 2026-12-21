from integrity import *
import re,collections,datetime
M=P('manifests')
F=P('research/archive/freeze')
def save(p,v):P(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def table(p,fields,rows):
 with open(p,'w') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
files=list(csv.DictReader((M/'migration-map.csv').open()))
imports={}
for x in files:
 if x['action']=='copy':
  f=P(x['destination'])
  assert f.is_file() and not f.is_symlink() and f.stat().st_nlink==1 and sha(f)==x['sha256']==sha(roots[x['origin']]/x['relative']),f
  imports[str(f)]=x
print(len(imports),'isolated and matched')
index={}
for k,r in roots.items():
 g=F/(k+'.git.json');h=F/(k+'.csv')
 repo=json.loads(g.read_text()).get(str(r),{})
 rev=repo.get('rev-parse HEAD','').strip() or 'tree:'+sha(h)
 item=dict(root=str(r),revision=rev,freeze=str(h),freezeSHA=sha(h),git=str(g),gitSHA=sha(g))
 index[k]=item
 if k.startswith('NER'):
  i=int(k[-1]);report=['qualification/qualification-report.md']*2+['qualification/report.md','qualification/qualification-report.md','REPORT.md','REPORT.md']
  p=r/report[i-1];e=r/['qualification/SHA256SUMS','qualification/manifest.sha256','qualification/manifests/delivery.sha256','qualification/manifest.sha256','artifacts.manifest','artifacts.manifest'][i-1]
  item.update(experiment=f'TCFP-EXP-{k}',report=str(p),reportSHA=sha(p),manifest=str(e),manifestSHA=sha(e),reportModified=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat(),purpose=['Architecture audit and mixed DIV counterexample','Digital repairs and replay against original failures','Executable model and numerical exploration','Locked P1 precision and retained affine revision','Word semantics, half fixed points and prefix demonstration','Bounded prefix transaction and seven further studies'][i-1],outcome=['partial','digital repair within enumerated gates','workload-dependent','routed P1, no board','29 proofs including one assisted','54 standard proofs and bounded output, timing simulations open'][i-1],replay=['preserved failure evidence only','regress.sh via inherited model','regress.sh','regress.sh','lean.sh and regress.sh','lean.sh, regress.sh, certificates.sh'][i-1])
save(M/'historical-index.json',index)
t=P('hardware/vivado/scripts/report.tcl')
paths=[a.replace(' ','/') for a in re.findall(r'\[file join \$repo_dir (rtl .*?\.v)\]',t.read_text())]
assert len(paths)==37 and 'read_xdc [file join $repo_dir tcfp_a200t_top.xdc]' in t.read_text()
closure=ner(6)/'results/closure'
flow=[]
for l in closure.read_text().splitlines():
 h,p=l.split()
 f='hardware/'+p if p.startswith('rtl/') else str(t) if p.endswith('.tcl') else 'hardware/targets/'+p
 assert imports[f]['sha256']==h
 if p.endswith('.v'):assert not re.search(r'[\x60]include|\$readmem',P(f).read_text())
 flow.append(dict(original=p,canonical=f,sha256=h))
assert paths==[i['original'] for i in flow[:-2]]
assert '11.765' in P(flow[-2]['canonical']).read_text()
profile=dict(id='TCFP-A200T-P1',part='xc7a200tfbg484-1',top='tcfp_a200t_top',clock_ns='11.765',ROWS=7,COLS=7,CLKS_PER_BIT=109,PROG_DEPTH=512,BATCH_DEPTH=16,explicitIncludes=[],explicitDefines=[],externalIP=[],memoryFiles=[],library='xil_defaultlib',otherTopFiles=sorted(p.name for p in P('hardware/rtl/top').glob('*top.v') if p.stem!='tcfp_a200t_top'))
save(M/'source-closure.json',dict(profile=profile,ordered=flow,identity=sha(closure),selected=imports))
reg=json.loads(P('formal/registry/declarations06.json').read_text())
components={}
for k,area in [('RTL','hardware/rtl/'),('SW','software/'),('FORMAL','formal/TCFPFormal/')]:
 subset=sorted((f,x['sha256']) for f,x in imports.items() if f.startswith(area))
 components[k]=dict(version='TCFP-'+k+'-0.1',area=area,count=len(subset),digest=hashlib.sha256(json.dumps(subset).encode()).hexdigest())
components.update(ARCH='TCFP-ARCH-0.1-draft',ISA='TCFP-ISA-0.1-draft')
save(M/'releases.json',dict(components=components,release='R01 private staging',target=profile,inputs=sha(closure),xdc=flow[-2],rtl=index['NER-04']['revision'],routed='2fa2dc69aa836732588cd370c7aa30652b46888d',formal=reg[0]['revision'],lean=sha(roots['ner06']/'lean-4.19.0-linux/bin/lean'),pins={f:sha(P('formal/TCFPFormal')/f) for f in ['lean-toolchain','lake-manifest.json','lakefile.toml']},qualifications=['TCFP-Q-'+k for k in ['PREFIX','MAC','OTHER','GRID','DIFF','ROUTE','RX','TIME']],reports=['TCFP-TR-%03d r1'%i for i in range(1,6)]+['TCFP-TR-002 Atlas A r1'],compatibility='P1 full linear, fixed schedule only for three-word refinement. No portable target or full ISA equivalence. Mapping included in SW.',manifests={p:sha(M/p) for p in ['source-closure.json','historical-index.json','migration-map.csv']}))
print('37 ordered sources + constraints and Tcl match',sha(closure))
cmd=P('hardware/rtl/io/tcfp_cmd_interface.v')
lines=cmd.read_text().splitlines()
rr=[]
for key,addr in re.findall(r"(REG_\w+)\s*= 5'h(\w+)",cmd.read_text())+[("5'd29","1D")]:
 nums=[i for i,l in enumerate(lines,1) if re.match(r'\s*'+key+':',l)]
 rr.append([addr,key if addr!='1D' else 'PRECISION',next((i for i in nums if i<470),'-'),next((i for i in nums if i>=470),'-'),str(cmd)])
assert len(rr)==30
table('architecture/registers.csv','hex name writeBranch readBranch source',rr)
claims=[]
def add(id,msg,label,k,path,scope,gap,ref,status='historical'):
 p=roots[k]/path if k in roots else P(path)
 claims.append([id,msg,index[k]['revision'] if k in index else 'R01',label,scope,str(p),sha(p),status,gap,k,ref])
for key,path,msg in [('TOPO','top/tcfp_a200t_top.v','A200T default 109 clocks per bit and 7x7 array'),('ISA','io/tcfp_cmd_interface.v','Nine packet formats and 512 program words'),('CYCLE','top/tcfp_toroidal_array.v','Periodic cardinal inputs, snapshot and sticky RUN receipts'),('ALU','core/tcfp_iterative_core.v','Tag-zero opcode outcomes in coverage.csv')]:
 add('A-'+key,msg,'REPORTED','NER-04','rtl/'+path,'source inspection, active build','partial mathematical coverage','TR-001','source checked')
for id,msg,kind,origin,file,scope,gap,tr in [
('Q-MAC','Multiplier induction, tile BMC and barrier safety','RTL-PROVED',6,'results/recheck2.log','Z3 depth 3 multiply, 17 tile, ABC PDR barrier, depth 12 cover','tile bounded, abstract responders','001'),
('Q-GRID','Two 21-command prefixes each span 507 clocks','SIM-OBSERVED',5,'results/grid.log','17 and -77, issue to done','no setup/readout','003'),
('Q-EDGES','113724 plus 24000 differential edges, zero unexplained differences','SIM-OBSERVED',5,'REPORT.md','linear MAC, distinct corpora','no host','002'),
('Q-MUT','4020 changed retirements','SIM-OBSERVED',5,'results/mutant.log','precision inversion','not 4020 independent mutations','002'),
('Q-HALF','Unique zero endpoint for word halving is false','REFUTED',5,'REPORT.md','raw -1 and zero','specific scalar map','002'),
('Q-NUM','W01 held endpoints 58/120 to 100/120','SIM-OBSERVED',5,'REPORT.md','paired historical CSV cases','no population claim','002'),
('Q-PREFIX','792 output bytes and checks across 21 commands','RTL-BOUNDED',6,'results/proof.log','PROOF.md, 3136 free bits, 15859 edges, fixed packets, no stalls, Yosys AIG and DRAT','no UART or Lean translation','003'),
('Q-WINDOW','3631 through 4138 inclusive, observation 4139','SIM-OBSERVED',6,'COMMAND_TRACE.csv','fixed transaction','payload later','003'),
('Q-DIFF','1052 cases, 440 safe grids, 38120 safe sites','SIM-OBSERVED',6,'REPORT.md','49 sites per grid','finite sample','003'),
('Q-OTHER','112 zero-error cases','SIM-OBSERVED',6,'results/algvl.csv','16 per family, seed 60602','retained events','005'),
('Q-EXTRA','Row and broadcast output refutations checked','RTL-BOUNDED',6,'results/extra.log','Yosys graph, DRAT, 15859 and 15827 edges respectively','fixed service, output scope','005'),
('Q-ROUTE','204927 routed, setup +0.038 ns hold +0.031 ns','IMPLEMENTED',6,'vivado/FINDINGS.md','Vivado 2025.2 A200T 11.765 ns','I/O unqualified','004'),
('Q-RX','Received 42 and 07 hex','SIM-OBSERVED',6,'results/routed.log','routed startup','no launch','004'),
('Q-TIME','Full serial and both timing corners timed out','BLOCKED',6,'vivado/FINDINGS.md','300 seconds simulation and 1200 per elaboration','physical gate open','004'),
('Q-BOARD','No physical result','BLOCKED',6,'vivado/FINDINGS.md','A200T','I/O constraints absent','004')]:
 add(id,msg,kind,'NER-%02d'%origin,file,scope,gap,'TR-'+tr)
for i in [5,6]:
 for v in json.loads(P('formal/registry/declarations%02d.json'%i).read_text()):
  if v['kind']!='theorem':continue
  add(('05-' if i==5 else '')+v['id'],v['type'],v['status'],'NER-%02d'%i,'TCFPFormal/'+v['module']+'.lean',v['name']+' '+','.join(v['axioms']),'model only','Atlas A '+v['equation'],'rebuilt')
alg=[]
for i,(f,recipe,goal,proof) in enumerate([
 ('row','west, F zero col 6','inclusive row','Other.rowScan'),('reverse','south, F zero row 0','suffix',''),('segment','north, F zero rows 2 and 6','two scans',''),('broadcast','north, zero phase and F, b top only','copy down','Other.broadcast'),('filter','east, unit F, zero b','circular 1 3 3 1',''),('triangular','north, half F except zero row 6','forward floor half',''),('polynomial','zero weights and phase, F cycling -2 to 2','four Horner stages','')]):
 row=list(csv.DictReader(open('algorithms/registry/cases.csv')))[i]
 id='TCFP-ALG-'+f.upper()+'-01'
 op={'broadcast':'401','filter':'442','polynomial':'442'}.get(f,'44a 42b 4c8')
 alg.append([id,recipe,op,row['launches'],row['span'],row['rx'],792,goal,proof or 'none','Q-EXTRA' if proof else 'sample only','algorithms/programs/current/'+f])
 add(id,goal+' matches 16 cases','SIM-OBSERVED','NER-06','fixtures/'+f,recipe+' P1 seed 60602 raw [-4096,4096]','Q-OTHER, compare final phase','TR-005')
alg.append(['TCFP-ALG-PREFIX-01','north, F zero row 6','44a 42b 4c8',21,507,949,792,'inclusive saturated columns','Slot.endToEnd','Q-PREFIX','algorithms/programs/current/golden'])
table('algorithms/registry/programs.csv','ID initialization words launches span rx tx result Lean RTL fixture',alg)
for id,log,msg in [('CERT','certificates','DRAT replay'),('REPLAY','replay','CSV, grid and event comparison'),('STUDIES','studies','112 retained event comparisons')]:
 add('R01-'+id,msg,'REPORTED','R01','results/'+log+'.log','Linux staged against frozen inputs','no new route','STATUS.md','replayed')
table(M/'claims.csv','ID statement revision evidence scope locator SHA256 status limitations origin reference',claims)
print(len(claims),'claims')
orig={}
for f in files:
 if f['origin'].startswith('NER') and (f['relative'].endswith('.sha256') or P(f['relative']).name=='SHA256SUMS') and not f['relative'].startswith('build/'):
  orig[f['sha256']]=f['destination']
rep=[]
for f in files:
 if f['relative'].startswith('build/') and f['sha256'] in orig:rep.append([f['destination'],orig[f['sha256']],f['sha256']])
table(M/'duplicate-lists.csv','replica authoritative hash',rep)
records=[]
for f in files:
 key=f['relative']
 if f['origin'] not in ('NER-05','NER-06','ner06'):continue
 if P(key).suffix in ('.drat','.aag','.cnf','.sby','.eqy','.sat','.dcp','.rpt','.sdf') or (key.startswith('results/') and key.endswith('.log')):
  records.append([f['origin'],key,f['destination'],f['sha256'],'inventory only, see claims for accepted runs'])
table('verification/qualification/evidence.csv','origin path reference sha256 disposition',records)
