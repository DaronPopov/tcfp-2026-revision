from client import *
import shlex
tag=sys.argv[1];assert tag.isalnum()
cmd=shlex.join(sys.argv[2:])
assert not pathlib.Path(f'results/{tag}.log').exists()
r=call('exec',cwd=os.getcwd(),timeout_secs=1300,cmd=f'(date -Is; {cmd}; e=$?; date -Is; echo "$e" > results/{tag}.exit; exit "$e") >results/{tag}.log 2>&1')
print(r)
