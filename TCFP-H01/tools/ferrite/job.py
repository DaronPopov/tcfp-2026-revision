from client import *
import shlex
tag=sys.argv[1]
assert tag.isalnum()
c=shlex.join(sys.argv[2:])
cmd=f'(date -Is; {c}; e=$?; date -Is; echo "$e" > results/{tag}.exit; exit "$e") > results/{tag}.log 2>&1'
assert not pathlib.Path(f'results/{tag}.log').exists()
print(call('bg_spawn',cmd=cmd,cwd=os.getcwd(),label='H01'+tag))
