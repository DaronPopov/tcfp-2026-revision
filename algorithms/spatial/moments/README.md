# M061 · resident channel moments

From the repository root, run the software example with assertions enabled.

~~~bash
python3 -B algorithms/spatial/moments/study.py
~~~

This checks 18 combinations of shape, profile and route. It uses recorded fixture replies and modeled streams. Each line includes SHA-256 of a summary and answers. These two digests must agree across all six paths per dataset. For later targets on a saved representation use the following Linux commands.

~~~bash
a=algorithms/spatial/moments
d=$(mktemp -d)
python3 -B "$a/study.py" "$d" > "$d/cases"
python3 -I "$a/query.py" 1 8 8 0 -17 < "$d/fixture.z" | python3 -c 'import sys,struct; print(struct.unpack(">16q",sys.stdin.buffer.read()))'
~~~

Arguments are expected generation, channels, length and one or more targets. The response contains one signed 64-bit big-endian value per channel in target-major order. The query process imports only standard library modules. No simulator, fixture path, old samples or input generation code is provided. The public generation must come from the caller. A self-consistent forgery is outside this contract.

## Full replay

~~~bash
bash algorithms/spatial/moments/verify.sh
bash formal/moments/paper.sh
sha256sum --quiet -c manifests/moments.sha256
~~~

Use a disposable export for the last two steps since the PDF is rebuilt in place. The verification script compares transactions and full retirement states against Icarus and the preserved emulator, rebuilds Lean, checks negative controls, regenerates CPU batches and compares counts and archived analysis. It prints a temporary directory holding exact .tx, .rx, .z and .in files plus new timings. Timings vary. Use CPU=3 or set CPU to an available core. Keep Python assertions enabled.

Linux x86-64, Python 3.14.4, Icarus 12, g++ 15.2, Lean 4.19.0 with existing locked packages. See [workstation dependencies](../features/README.md), [historical replay](../../../REPRODUCE.md) and [results](../../../research/moments/README.md). Study and query use standard Python only. No Windows simulation qualification.
