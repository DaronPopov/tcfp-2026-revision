# TCFP-H02 · Physical performance of the Basys 3 four-tile array

Private report · 21 December 2026 · TCFP-H02-2X2-r1

**Limited physical cycle measurement following a deliberate reset. Cold-start epoch verification failed.** The first hardware query returned the expected calibration values but epoch zero. The host rejected this before computing. A deliberate center-button reset on the unchanged image yielded epoch 1. [Failure record and digital reproduction](STARTUP.md). Unattended commissioning remains blocked. No frequency calibration.

## Device and instrumentation

R01 plus H01 parent 57394d3d396dd6507a7cb808b9367fd46b4188e4, Linux host daron-ROG-Strix-G15CE-G15CE, Digilent Basys 3 ending A297, explicit interfaces 00 JTAG and 01 UART, one 0x0362d093 Artix-7. Board revision remains unconfirmed. Selected xc7a35tcpg236-1. The wrapper retains its elaboration name h01. The [profile](../hardware/targets/basys3-h02/profile.json) and [source list](../hardware/targets/basys3-h02/source-closure.json) distinguish the new instrumented build. Image SHA-256 c8f6ba7bfd98a48f399cd6c2736f629df089a62734c003c6f3e43f7295cf45f6. Owner approved this exact device and image. One volatile load via Ferrite and openFPGALoader 1.0.0, STAT 0x501079fc, DONE high, no CRC or ID errors. Owner observed normal LD0. No flash writes. The pre-existing volatile content was not independently attested.

The [Digilent board reference](https://digilent.com/reference/_media/reference/programmable-logic/basys-3/basys3_rm.pdf) and retained H01 board review support the unchanged onboard pin choices. The signed I/O report confirms W5 reference, U18 button, U16 LED, B18 RX and A18 TX, LVCMOS33. No new pins. The PLL derives nominal 50 MHz from 100 MHz. H01's two first-stage exceptions for asynchronous button and RX explain both input delay findings. CDC reports two safe crossings and no unsafe or unknown ones. Zero unconstrained internal endpoints. Same 0–15 ns output budgets. See [AMD timing report guide](https://docs.amd.com/r/en-US/ug906-vivado-design-analysis/Report-Timing-Summary) and local signed.rpt. No ILA.

Vivado 2025.2 build 6299465, default placement and routing commands, two threads, no seed sweep. All 21,872 routable nets routed. Setup +1.543 ns and hold +0.020 ns, TNS and THS zero. No blocking DRC. DSP input and register pipeline warnings and methodology warnings for asynchronous drivers, RAM timing and wide multipliers retained. H01 to H02 increases were 453 LUTs (+4.09%), 1,207 FFs (+13.29%), 385 occupied slices (+9.85%) and 1,620 routed nets (+8.00%). Both use 52 DSP and half a BRAM tile. Slack decreased 0.290 ns setup and 0.015 ns hold. These are paired routed design differences including placement effects. See [complete comparison](../results/resource-comparison.csv) and [DCP/report identities](../manifests/implementation.sha256).

## Evidence chain

The H01 grid model uses two Boolean axes. Opposite taps alias on each axis. H01.vertical, horizontal and forget describe two ordered passes with a masked wrap edge. In row-major order biases MAX, MIN, 1, −1 give saturated column results MAX, MIN, MAX, MIN from initial phases 17 and −77. H01.short explains the shorter control's residual dependence. H01.halves identifies the fixed words for the full product by 32768. H01.budget describes a sum of specified durations. See /home/daron/TCFP-H01/formal/H01.lean. These statements are distinct from the timestamps and physical samples.

H01's C++ step model regenerated all 1,024 original vectors before appending 20 repeat variants. Icarus compared 1,044 cases and 4,306 commands, all state lanes, response bytes, issue, step, commit masks and completion edges. Serial simulation checked one complete prefix including 96 telemetry bytes. The monitor projected to the same sampled schedule. No universal instrumented RTL theorem. [Contract](MEASUREMENT_CONTRACT.md) · [limits](LIMITATIONS.md) · [test plan](BENCHMARKS.md).

## Observed latency

Two owner-confirmed center resets, no additional configuration or power cycle. Both reset sessions gave zero initial lanes, status and step count, 04010000 signature, 00ff0200 capabilities, 48303201 monitor ID, zero sequence and ready flag. Two identical reads per startup. Independent delay-count comparisons returned exactly 1, 2, 10, 100, 1,000 and 10,000 fabric intervals in each epoch. They exercise the low 14 bits of the same tick source against a separate delay register. They do not calibrate the oscillator. One earlier cold-start rejection, zero Y launches on that attempt.

Epoch 1 passed 32/32. Epoch 2 passed 1,600/1,600 in 179.226 s including telemetry from first setup to final validation. It covered H01 fixture IDs 0–999 and 30 repetitions of 20 additional schedules. Thus 1,020 distinct fixture IDs, including deliberately repeated inputs. All 1,632 program spans differed from predictions by zero cycles. Zero responses mismatched, zero program timeouts, no discarded slow samples. The monitor counted 63,646 command retirements with disjoint complete receipt masks. It recorded 5,146 individual timing entries. Later commands within long runs have aggregate evidence and verified final state only. [Raw sessions](../verification/physical/) · [offline audit](../results/analysis.log) · [programs](../results/program-cycles.csv) · [command detail](../results/command-cycles.csv).

|Epoch 2 original fixtures|Samples|Issue through final done|Nominal time|
|---|---:|---:|---:|
|Column prefix|111|142|2.84 µs|
|Row scan|108|142|2.84 µs|
|Broadcast|109|44|880 ns|
|Short control|2|69|1.38 µs|
|Directional|4|20|400 ns|
|Half product|3|21|420 ns|
|Other ALU|663|20 to 132|400 ns to 2.64 µs|

![Matched physical and predicted latency](../results/latency.svg)

The 2,208 commands in those 1,000 cases include 500 opcode 0 additions and 275 opcode 1 subtractions at 20 clocks, 614 opcode 2 products at 21, 55 opcode 4 cases at 72 and 92 at 132. Encodings 3, 5, 6 and 7 each took 20 in this sample. Each command counts one controller retirement, irrespective of internal arithmetic. In fixtures 12 and 20 the first commit arrived at offset 21 and the last at 70, a 49-clock skew. Both retired at 72. Every other original command had zero measured skew. [Stage distributions](../results/stages.csv).

    Column fixture 0, fabric intervals from first I
    B −3   I 0    S 9   P 19   D 21
           I 25   S 34  P 43   D 45
           I 49   S 58  P 67   D 69
           I 73   S 82  P 92   D 94
           I 98   S 107 P 116  D 118
           I 122  S 131 P 140  D 142   F 143

The two 044a, 042b, 04c8 groups took 122 command clocks plus 20 handoff clocks. Admission to runner exit took 146. Last commit to retirement took two. Final Q confirmed the lanes after the Y reply. On the first accepted physical sample the absolute tick pair was 357456029 and 357456171. Edge offsets for intermediate issues use the four-clock handoff measured digitally and corroborated in aggregate. The design does not timestamp each handoff independently. The two independent columns (or rows with horizontal mask) use all four physical participants. Broadcast propagates two source values. Local half products do not require intersite dependencies. The half fixture moved −1,0,−3,3 to −1,0,−2,1 after one pass and −1,0,−1,0 by pass four, unchanged at 16, 64 and 256. The latter grid has zero one-step residual under the half map. This is sampled evidence. No general convergence result.

## Autonomous throughput

The existing Y descriptor repeats uploaded words without host intervention. The sweep repeats one masked three-command prefix pass on the same evolving grid. It does not process 256 independent inputs. For k passes the predicted span is 61k command clocks plus 4(3k−1) handoff clocks. All 30 samples at each size matched.

|Passes|Commands|Observed clocks|Nominal µs|
|---:|---:|---:|---:|
|1|3|69|1.38|
|4|12|288|5.76|
|16|48|1,164|23.28|
|64|192|4,668|93.36|
|256|768|18,684|373.68|

At 256 passes this gives 2.055 million completed commands/s and 8.221 million tile commit receipts/s inside the measured interval at nominal frequency. The first issue omits an incoming gap, so shorter windows have a slightly higher calculated rate. At 256 repeats the single-word add took 6,140 cycles, multiply and half each 6,396. No single-site mask comparison or scheduling change. [Rates by family](../results/throughput.csv) use sums of within-program intervals. These exclude between-launch time. Only the contiguous Y windows measure sustained internal work.

![Autonomous stream](../results/batch.svg)

## Host and software comparison

The first 1,000 epoch 2 programs took 112.012 s including telemetry, 8.928 fully checked programs/s and 2,462 ordinary payload bytes/s across both directions. Six ordinary exchanges had median 95.968 ms, range 95.589–96.285, p95 96.110 and p99 96.149. The H01 matched seed and fixture order had median 95.975 ms. Logging differs, so this is descriptive. The added M read and validation had median 16.008 ms and max 31.995 ms including an intentional duplicate read. No subtraction of these medians. Across paired ordinary transactions the summed nominal I-to-D spans were 0.001308% of summed host time. The balance includes setup, UART, software and waiting. A typical prefix carried 145 request and 137 response bytes. At configured 115200 8N1 this represents 12.587 ms TX and 11.892 ms RX payload wire budgets separately. No measured pin-level decomposition. Six quiet guards each request at least 2 ms. Median Y write through host receipt was 13.869 ms, similar to the final Q at 13.870 ms despite different payload sizes. USB and OS buffering cannot be separated here. No serial flooding or per-call reconnect comparison.

![Host timing](../results/host.svg)

The single-thread native H01 step model on i7-11700 used GCC 15.2.0, C++20 -O3 -march=native and steady_clock. One warmup then 100 calls per original input, grid and config copy, command decode, all steps and final equality included. Preparsed inputs, no file I/O in timed regions. Median of the 111 per-input prefix medians was 586 ns versus 2,840 nominal ns for the FPGA issue window and 95.981 ms median six-exchange prefix host time. The CPU benchmark includes model overhead and timer granularity, whereas the FPGA windows differ in service scope. No general performance advantage follows. [CPU samples](../results/cpu.csv) · [packet breakdown](../results/packets.csv) · [all distributions](../results/distributions.csv).

## Disposition

The authorized H02 image was last observed in epoch 2, sequence 1600, with the final snapshot repeated successfully. Host traffic stopped and the port was released. No reset or image swap followed. Protected checks matched before and after including H01, the 39-input P1 closure, 3,836 and 11,874 baseline checks and 216 NER-06 artifacts. The canonical checkout stayed clean. Jobs used an 8 GiB per-scope cap and no swap, with about 39 GiB disk free. Implementation peak process RSS was 2,433,232 KiB. No push or commit.

**Recommended next task** is to qualify epoch initialization on synchronized reset release after PLL lock, then compare authorized cold starts against button resets. This directly addresses the observed rejection without changing computation.

[Qualification](../verification/qualification/gates.csv) · [Reproduce](REPRODUCE.md) · [Recovery](BRINGUP_RECOVERY.md)
