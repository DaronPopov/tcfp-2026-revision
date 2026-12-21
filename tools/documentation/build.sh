source tools/reproduce/env.sh
python3 tools/documentation/registry.py
python3 tools/documentation/render.py
out=$(mktemp -d "$W/build.XXXXXX")
for i in 1 2;do
 bash tools/documentation/papers.sh | tee "$out/$i.log"
done
a=$(head -1 "$out/1.log"); b=$(head -1 "$out/2.log")
"$W/venv/bin/python" tools/documentation/validate.py "$a" "$b"
"$W/venv/bin/python" tools/documentation/compare.py "$a" "$b"
echo "$a" > "$W/delivered"
cp "$a"/TCFP*.pdf docs/pdf/
mkdir -p results/tex/{first,second}
cp "$a"/TCFP*.log results/tex/first/
cp "$b"/TCFP*.log results/tex/second/
