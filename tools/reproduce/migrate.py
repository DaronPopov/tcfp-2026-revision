from integrity import *
import shutil
def target(label,path):
 a,*b=path.split('/')
 if label=="NER-04" and path=="build/final/scripts/report.tcl":return P("hardware/vivado/scripts/report.tcl")
 if '__pycache__' in path:return
 areas={'NER-04':{'rtl':'hardware/rtl','scripts':'hardware/vivado/scripts','tcfp_a200t_top.xdc':'hardware/targets/tcfp_a200t_top.xdc','mapping':'software/mapping','emulator':'software/emulator','docs':'architecture/contracts','research':'algorithms/numerical'},
 'NER-05':{'fixtures':'algorithms/programs/legacy','verification':'verification/rtl/coupling','experiments':'verification/regressions/legacy','tests':'verification/differential/coupling'},
 'NER-06':{'TCFPFormal':'formal/TCFPFormal','tests':'verification/differential/prefix','algorithms':'algorithms/studies','verification':'verification/rtl/prefix','fixtures':'algorithms/programs/current','vivado':'hardware/vivado/qualification','COMMAND_TRACE.csv':'verification/qualification/COMMAND_TRACE.csv'}}
 dst=areas.get(label,{}).get(a)
 if dst:return P(dst,*b)
if __name__=='__main__':
 plan=[]
 for lab,root in roots.items():
  for r in csv.DictReader(open('research/archive/freeze/'+lab+'.csv')):
   if r['type']=='dir':continue
   dst=target(lab,r['relative'])
   plan.append([lab,r['relative'],r['git'],r['sha256'],str(dst or r['original']),'copy' if dst else 'reference',r['role'],'sha256' if r['sha256'] else r['target']])
 with open('manifests/migration-map.csv','w') as out:
  w=csv.writer(out);w.writerow('origin relative revision sha256 destination action role check'.split());w.writerows(plan)
 print(len(plan),'mapped',sum(row[5]=='copy' for row in plan),'selected',flush=True)
 if '--apply' in sys.argv:
  for label,rel,rev,h,d,action,*_ in plan:
   if action=='reference':continue
   p=roots[label]/rel;q=P(d)
   assert p.is_file() and h and sha(p)==h
   q.parent.mkdir(exist_ok=True,parents=True)
   if not q.exists():shutil.copy2(p,q)
   assert not q.is_symlink() and not q.samefile(p) and sha(q)==h
