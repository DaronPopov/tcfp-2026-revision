from bench import *
w=Path(sys.argv[1]).resolve()
prep(w)
for name in ['mixed','lifetime','badwrite']:print(bench(w,name))
