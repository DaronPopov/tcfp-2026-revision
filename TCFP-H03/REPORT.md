# TCFP-H03 · startup reliability and controller timing

Private engineering report · 21 December 2026 · [Gate table](STATUS.md)

## Executive decision

**Partial / failed physical startup. Controller characterization complete.** H03-R.r1 was loaded once by volatile JTAG. Status and heartbeat were normal, but two distinct read requests received no bytes. Physical timing, epoch and application signature are unknown. The campaign stopped before a single compute command. No H03 reliability or performance qualification is claimed. H03-C remained an isolated digital experiment. The historical R01, H01, H02 and NER checks matched before and after. No commit, upload, flash change, fallback load or automatic reset.

H02's original rejected epoch-zero record occurred after configuration with no evidence of power removal. A one-edge failure to update epoch reproduced all 96 bytes. This is a sufficient digital explanation. The board cause remains unresolved. R1 allocates the epoch after PLL holdoff, gates the serial receiver until calibration and preserves compute timing. Digital R1 schedules passed. R1's absence of any reply is a different observation from H02 returning a coherent epoch-zero packet.

The 20-clock add comprises 9 clocks to tile start, 9 to commit, 2 to retirement. C1 moved the continuing program RAM address update to the preceding retirement. It removed one of four inter-command clocks in simulation without shortening a standalone command. The column prefix dropped from 142 to 137 simulated clocks. No physical gain was measured.

## Physical evidence and stop

The owner confirmed the available Basys 3 ending A297 and authorized only H03-R SHA-256 `51ea36827d664739d910ea8a65f0ea90f8a203f71c4b56db35a0283b2b32a0b6` for at most 20 powered loads, one post-power-cycle load, 20 reconnects, one manual reset and the corpus. The operator selected a smaller manual budget than the requested 10 cold and 50 warm starts. No approval for C1. [Image profile](profiles/H03-R/profile.json) · [timing review](qualification/R1.md).

|Category|Approved plan|Attempts|Passed|
|---|---:|---:|---:|
|Powered volatile configuration plus first program|20|1|0|
|Owner power removal then configuration|1|0|0|
|Owner button reset|1|0|0|
|Qualified reconnect plus program|20|0|0|
|Matched physical benchmark|1,632 programs|0|0|

The one explicit diagnostic port reopen is outside the qualified reconnect population. At 20:52:43 UTC, after the loader returned, the independently queried STAT was 0x501079fc (DONE, INIT, lock and EOS high, CRC/ID/overtemperature clear). Host wrote 4d about 32.37 ms after starting the STAT command, with no added delay. No byte arrived after 652.62 ms. The owner confirmed LD0 blinking and separately authorized a diagnostic reopen. At 20:53:37 the host queued 521d on the same identified interface. It returned zero bytes in 653.28 ms. The conditional M reads were never sent. The campaign did not restart. [First attempt](physical/raw/powered1.jsonl) · [diagnostic](physical/diagnostic.jsonl) · [timings](analysis/attempts.csv).

![UART timeout observations](analysis/startup.svg)

These durations are host waits. They give no valid time-to-ready observation. A successful write syscall is not pin-level proof. Independent STAT establishes configuration status, not cryptographic identity of resident contents. The last recorded load is R1, with application state unverified and UART closed. No true power cycle or warm reset occurred during H03. The board must be treated as unavailable for unattended compute. No evidence supports a statistical reliability estimate.

## What the evidence narrows

[Root-cause review](startup/REVIEW.md) · [hypotheses](startup/hypotheses.csv) · [protocol](startup/CONTRACT.md) · [R1 patch](profiles/H03-R/changes.diff)

RX clear now depends on admission. If epoch allocation misses, that gate itself can hide all diagnostics. A persistent closed gate would explain both silences. The first access was later than the nominal digital holdoff and the second much later, weakening a short host-delay explanation. LED activity confirms neither admission nor serial transport. Other live possibilities include startup, RX synchronization, USB buffering or transport, parser and TX failure. No internal observation distinguishes them. The signed timer cell alone produced epoch 1 then 2 with admission after 10040 ticks in a controlled functional simulation. This rules out an always-closed gate in that model. See results/cone.log, origins.log, conetest.log. No SDF, analog startup simulation or full netlist claim.

## Replay and controller accounting

Icarus matched the seeded 1,024 original cases plus 20 extension schedules. The full digital replay separately exercised the 32 plus 1,600 H02 schedule order and a 512-word dependency chain, 64,158 retirements total. These populations overlap. The reference compares replies, issue, all four receipt masks, 16 signed lanes at each D, status and progress. Startup tests include early input, interruption, duplicate/missing pulses, wrap, snapshot stability and mutation controls. The testbench forces byte service in the bulk test. A separate serial simulation checks a prefix and M. Neither covers arbitrary parser traffic. Yosys assertions, unisim tests and five Lean 4.19.0 statements are scoped separately in [reproduction](REPRODUCTION.md). See [cycle ledger](experiments/CONTROLLER.md), [all command boundaries](analysis/ledger.csv) and [actual pipeline samples](experiments/pipeline.csv).

![Digital add intervals](analysis/waterfall.svg)

|Matched program|Commands|H02 and R1 digital I→D|C1 digital I→D|R1 → C1 B→F|Reduction|
|---|---:|---:|---:|---:|---:|
|Add, subtract, directional|1|20|20|24 → 24|0%|
|Half product or multiply|1|21|21|25 → 25|0%|
|Division, observed classes|1|72 or 132|72 or 132|76 or 136 unchanged|0%|
|Broadcast|2|44|43|48 → 47|2.27%|
|Short prefix|3|69|67|73 → 71|2.90%|
|Column or row|6|142|137|146 → 141|3.52%|
|256 three-word passes|768|18,684|17,917|18,688 → 17,921|4.11%|

![Paired digital durations](analysis/timing.svg)

The long stream saves 767 gaps. At an assumed 50 MHz this would correspond to 358.34 µs instead of 373.68 µs, about 2.143 versus 2.055 million retirements/s over the single autonomous interval. C1 has no timing signoff. Only H02 has historical physical counts. No H03 CPU comparison or scaling claim.

![Conditional autonomous rates](analysis/throughput.svg)

The [experimental patch](profiles/H03-C/changes.diff) leaves the timer and hardware identity unchanged because it is simulation only. Never load it as R1. For each of 1,044 programs the checker aligns the kth I, relative pulse times and masks, D state, ordered responses and M layout outside variable timestamps. It requires three launch clocks, each original model duration, three inter-command clocks and one drain. All 4,306 retirements matched. [Paired table](analysis/digital.csv) · [formal schedule arithmetic](formal/Schedule.lean). This is finite transaction-level evidence, not arbitrary-stream equivalence. No adoption while physical reliability is blocked. Independent work on 49 tiles would need its own barrier and routing proof.

![Routed resources](analysis/fit.svg)

## Delivery and next step

10 PASS, 1 FAIL, 2 BLOCKED, 1 NOT RUN, 4 NOT APPLICABLE. See [machine ledger](qualification/gates.csv), [resource data](analysis/resources.csv) and [protected history](baseline/README.md). Local path /home/daron/TCFP-H03. Vivado jobs were sequential with 8 GiB job caps. External generated products remain under ~/.cache/tcfp-h03. No calibrated oscillator, confirmed PCB revision, board-wide reliability, universal controller proof, A200T hardware, or netlist timing-corner conclusion.

**Next experiment** should independently observe the synchronized release, epoch strobe, admission bit and RX-valid activity before gating the only diagnostic path. First simulate a read-only startup status path independent of compute admission. Keep work commands closed until calibration. A separately signed and authorized observation image could then discriminate admission failure from transport failure. Preserve R1 and both timeouts. No further hardware action is authorized by this report.
