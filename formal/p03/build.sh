set -eu
source tools/reproduce/env.sh
root=$PWD
d=$(mktemp -d)
sed 's/lake env lean Dynamic.lean/lake env lean -o .lake\/build\/lib\/lean\/Dynamic.olean Dynamic.lean/' formal/dynamic/build.sh >"$d/old"
echo 'cp "$root/formal/p01/Local.lean" .; lake env lean -o .lake/build/lib/lean/Local.olean Local.lean; cp "$root/formal/p02/PipelineStep.lean" .; lake env lean -o .lake/build/lib/lean/PipelineStep.olean PipelineStep.lean; cp "$root/formal/p03/Chain.lean" .; lake env lean Chain.lean' >>"$d/old"
bash "$d/old"
