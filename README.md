# TCFP · private processor research

**Reader guide | R01 | 21 December 2026 | Daron Popov**

The active design has 49 clocked tiles. Each updates four signed fixed-point lanes after sampling a periodic neighborhood. In the best characterized program a mask breaks the wraparound dependency. Seven rounds then compute seven inclusive column scans, even when sums clip. The bounded result starts at the digital command interface. The board is unqualified.

|Read in this order|Private report|Editable source|
|---|---|---|
|1 · Machine state, wiring, instructions and clocks|[TR-001 Architecture and instruction set](docs/pdf/TCFP-TR-001.pdf)|[TeX](docs/publications/TCFP-TR-001.tex)|
|2 · Why the real half contraction has two discrete endpoints|[TR-002 Mathematical foundations](docs/pdf/TCFP-TR-002.pdf)|[TeX](docs/publications/TCFP-TR-002.tex)|
|3 · Quantifiers, proof dependencies and trust|[Atlas A · 54 theorem statements](docs/pdf/TCFP-Atlas.pdf)|[Generated TeX](docs/publications/TCFP-Atlas.tex)|
|4 · Exact schedule, clipping and certificates|[TR-003 Finite-step computation](docs/pdf/TCFP-TR-003.pdf)|[TeX](docs/publications/TCFP-TR-003.tex)|
|5 · Internal timing and incomplete simulations|[TR-004 Digital implementation](docs/pdf/TCFP-TR-004.pdf)|[TeX](docs/publications/TCFP-TR-004.tex)|
|6 · Packets, example and measured mappings|[TR-005 Programmer reference](docs/pdf/TCFP-TR-005.pdf)|[TeX](docs/publications/TCFP-TR-005.tex)|

For engineering work start at the [architecture contract](architecture/README.md), [active RTL](hardware/rtl/top/tcfp_a200t_top.v), [emulator](software/emulator/src/model.cpp) or [program catalog](algorithms/registry/programs.csv). For an audit follow a [claim](manifests/claims.csv) to its hashed evidence, or an [equation](formal/registry/equations.json) to the [formal registry](formal/registry/README.md) and [Lean sources](formal/TCFPFormal).

[Status](STATUS.md) · [R01 report](R01.md) · [Reproduction](CONTRIBUTING.md) · [History and rollback](research/archive/README.md) · [Versions](CHANGELOG.md) · [Research choices](ROADMAP.md)

Original milestone reports on this machine — [01 audit](../tcfp-revision-2026/NER-01/qualification/qualification-report.md), [02 repairs](../tcfp-revision-2026/NER-02/qualification/qualification-report.md), [03 emulator](../tcfp-revision-2026/NER-03/qualification/report.md), [04 precision](../tcfp-revision-2026/NER-04/qualification/qualification-report.md), [05 theory](../tcfp-revision-2026/NER-05/REPORT.md), [06 bounded qualification](../tcfp-revision-2026/NER-06/REPORT.md). These links assume the original sibling directory. [Exact locations](manifests/historical-index.json) remain authoritative.
