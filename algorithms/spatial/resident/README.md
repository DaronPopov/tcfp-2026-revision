# Resident double integration and two-hop detail · A04

From the checkout root, run the portable standard-library example with assertions enabled.

~~~bash
python3 -B algorithms/spatial/resident/pipeline.py
~~~

On Windows with a compatible Python installation use `py -3 -B algorithms/spatial/resident/pipeline.py`. The study ran on Linux only. The example prints the expanded words and first column for an impulse. [Exact specification](../../../research/resident/machine.md) · [Application contracts](../../../research/resident/cards.md) · [Costs](../../../research/resident/README.md) · [Audit](../../../research/resident/gates.md)

The mapper builds packet bytes in memory. No device commands are sent. For a deterministic qualification replay and new timings use Bash at the root.

~~~bash
a=algorithms/spatial/resident
bash "$a/verify.sh"
d=$(mktemp -d)
CPU=3 bash "$a/bench.sh" > "$d/new-timings.jsonl"
sha256sum --quiet -c manifests/resident.sha256
python3 -B research/retention/links.py
~~~

Use Python 3.14.4, Z3 4.13.3, g++ 15.2.0, Icarus 12.0 and Lean 4.19.0 with pinned R01 Mathlib packages. The benchmark uses Linux taskset, a supported CPU index, GNU inline assembly and native optimization. The simulation oracle uses C++20 -O1. Seeds are 40400+n with impulse and signed edge controls. No online dependency or hardware is needed once tools and the external Lake and TeX caches are available. Compile timeout 90 s, simulation 650 s per profile sequentially, Z3 10 s. Use a few GiB of free temporary storage. Two profiles and one proof build suffice. Avoid optimization flags that disable Python assertions.

The verification script regenerates witness logs, charts and CSV from archived samples, replays both profiles and checks the Lean audit. [Native source](cpu.cpp) checks both CPU implementations against the conventional spec before recording the distributions. New timing measurements vary. The publication uses the existing [TeX environment](../../../CONTRIBUTING.md) and LuaHBTeX 1.22.0. Build in a disposable checkout because the script replaces only TR-010.pdf.

~~~bash
bash formal/composition/paper.sh
sha256sum --quiet -c manifests/resident.sha256
~~~

For older controls use the [root guide](../../../REPRODUCE.md) and a Git clone with the full A03 ancestry. External workstation archives remain necessary for the historical vendor-artifact audit. Never run a physical launcher as part of this reproduction.
