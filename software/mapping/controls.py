"""Materialize the rejected instance classes and independently test stencil membership."""
from mapping import *
import csv,sys
from hashlib import sha256
def recognize(A,box,reduction):
 if box:return 'box'
 if reduction:return 'reduction'
 if A.shape!=(49,49) or not np.array_equal(A,A.T):return 'asymmetric'
 grid=np.arange(49).reshape(7,7)
 dirs=[np.roll(grid,k,axis).flatten() for axis,k in [(0,1),(0,-1),(1,-1),(1,1)]]
 vals=A.copy()
 for idx in [grid.flatten(),*dirs]:
  v=A[np.arange(49),idx]
  if np.ptp(v)>1e-12:return 'nonuniform'
  vals[np.arange(49),idx]=0
 return 'nonlocal' if np.any(vals) else 'torus'
def generate(c):
 g=c['group'];i=c['index'];lam,h,v,_=c['coeff']
 A=(lam+2*h+2*v)*np.eye(49)
 for axis,k in [(0,h),(1,v)]:
  for d in [-1,1]:
   A[np.arange(49),np.roll(np.arange(49).reshape(7,7),d,axis).flatten()]-=k
 if g=='dense':
  vec=np.random.default_rng(c['seed']).normal(size=49);A+=np.outer(vec,vec)
 if g=='Dirichlet':
  for j in range(7):
   for a,b in [(j,42+j),(7*j,7*j+6)]:A[a,b]=A[b,a]=0
 if g in ['heterogeneous','long-range']:
  t=np.zeros(49);t[i]=1;t[i+(1 if g=='heterogeneous' else 2)]=-1;A+=np.outer(t,t)
 return A
with open(sys.argv[1],'w',newline='') as f:
 out=csv.writer(f);out.writerow(['id','classification','min_eigenvalue','max_eigenvalue','matrix_sha256','box_bound','global_mean_constraint'])
 for c in manifest['cases']:
  if c['work'] not in ('W05','W06'):continue
  g=c['group'];A=generate(c);ev=np.linalg.eigvalsh(A)
  mode=recognize(A,g=='box',g=='reduction')
  try:compile_case(c)
  except ValueError:assert mode!='torus'
  else:assert mode=='torus'
  out.writerow([c['id'],mode,ev[0],ev[-1],sha256(A.astype('<f8').tobytes()).hexdigest(),(.01*(c['index']+1) if g=='box' else ''),0 if g=='reduction' else ''])
