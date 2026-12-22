# Retained-state repairs · A02 v1

This offline extension keeps the A01 two-word program resident. It generates packet bytes and never opens a device. Start with the endpoint comparison from the repository root.

~~~bash
python3 -B algorithms/spatial/reuse/planner.py
python3 -B algorithms/spatial/reuse/crosscheck.py
~~~

On Windows with Python 3.14 use `py -3.14 -B algorithms/spatial/reuse/planner.py` from the root. The example is standard-library Python. Only Linux was tested. The full research workflow remains Linux based.

|Descriptor|At each changed tile|Autonomous repeats|
|---|---|---|
|full|Write old phase, field, old coupling, new bias|Full A01 horizon L, even for a null update|
|plain|Same replacement|Longest affected path H in vertices|
|seed|Write clipped old coupling plus new bias as phase, preserve field and coupling|Maximum of H−1 and zero|

Zero repeats mean **omit the launch**. All three policies query the full grid. A valid grid must have a matching phase and coupling, exact fields, an authoritative old bias vector and an uninterrupted idle session. The [planner](planner.py) checks the prior host record and rejects unsupported inputs. Its profile name and revision are metadata supplied by the host. They do not attest live hardware.

[Cases](cases.py) generate complete versions. [Qualification](qualify.py) creates the legal packet stream, compiles profile sources and checks every retirement. [Model controls](audit.py) exercise invalidation and range certificates. [SMT](symbolic.py) emits bounded unit-graph checks to local Z3. [Results](../../../research/reuse/README.md) include all costs and failure cases.

## Repeat the study

~~~bash
bash algorithms/spatial/reuse/reproduce.sh
python3 -B algorithms/spatial/reuse/cost.py time
source tools/reproduce/env.sh
bash formal/reuse/build.sh
~~~

Use Python 3.14.4 without optimization, Bash, g++ 15.2.0 with C++20 -O1, Icarus 12.0, Z3 4.13.3, Lean 4.19.0 and the pinned R01 Mathlib cache. Supply PACKAGES as an absolute Lake packages path when necessary. Each simulation uses one process, one side at a time. Timeouts are 90 seconds for compile and 650 seconds for simulation per side. Each SMT query has a 15-second limit. Timeout is inconclusive. Temporary builds remain outside the checkout. The timing command writes new samples to standard output. Wall times are not golden data.

Run `bash formal/reuse/paper.sh` in a disposable checkout with the [R01 TeX setup](../../../CONTRIBUTING.md) for a double build of TR-008. The driver replaces the generated TR-008 PDF in that checkout. No prior publication is regenerated in place.
