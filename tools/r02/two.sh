set -eu
d=$(mktemp -d)
python3 -c 'import json
for path,_ in json.load(open("hardware/profiles/H05-C.json"))["ordered_inputs"]:
    print(path)' > "$d/sources"
iverilog -g2012 -DH01_SIM -s two -f "$d/sources" -o "$d/sim" TCFP-H05-resume/C/simulation/two.sv
vvp "$d/sim"
