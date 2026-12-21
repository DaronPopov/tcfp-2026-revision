# TCFP-H01 · Basys 3 microarray

**PARTIAL PHYSICAL BRING-UP — BLOCKED at G03 (PCB revision unknown). Four-tile computation demonstrated.**

Working root /home/daron/TCFP-H01. Owner identified the powered Basys 3 and confirmed stable power and no other boards. Read-only discovery observed the FT2232 at USB path 10.4 and one JTAG Artix-7 35T, IDCODE 0x0362d093. The USB serial ends A297. Interfaces 00 and 01 are the JTAG and serial sides. The device code does not encode PCB revision or package. The actual silkscreen revision remains unconfirmed. See [operator card](BRINGUP.md) for required physical checks. The owner subsequently authorized a single volatile configuration of the exact image.

## Digital release

[Profile](../hardware/targets/basys3/profile.json) · [Inputs](../hardware/targets/basys3/source-closure.json) · [Artifact hashes](../manifests/builds.json) · [Tool audit](../tools/ferrite/README.md)

Vivado 2025.2 build 6299465, xc7a35tcpg236-1. W5 100 MHz reference to 50 MHz PLL/BUFG, 115200 baud, 8N1. Exact measured route reports and checkpoints reside in /home/daron/.cache/tcfp-h01 under the indicated run name. The final image is /home/daron/TCFP-H01/hardware/targets/basys3/bitstreams/H01-2X2.bit. SHA-256 ffdff27682dd175ae997cf3d87d1347b557795e1ff47b61ac58128e7c8719d36.

|Run|Tiles|LUT|FF|DSP|BRAM tiles|Routed nets|Setup / hold ns|Disposition|
|---|---:|---:|---:|---:|---:|---:|---|---|
|single|1|5891|6226|13|0.5|11288|+6.969 / +0.015|Fit only, invalid initial constraints|
|pair|4|12546|11160|52|0.5|23131|+1.387 / +0.021|Retained RAM async control warning, rejected|
|release|4|11075|9085|52|0.5|20252|+1.833 / +0.035|Selected|

All 20,252 routable nets completed, zero routing errors. The selected signed checkpoint reports zero TNS and THS, +3.000 ns pulse width slack and no unconstrained paths. The original output maximum was supplemented by a minimum of 0 ns after route in vivado/signoff.tcl. Both constraints are part of the release. Two asynchronous input endpoints reported safe, zero unsafe/unknown. No critical warnings or errors in the selected implementation or bitstream generation. See signed.rpt, signed_check.rpt, boundaries.rpt, cdc.rpt, io.rpt, bitcheck.rpt, method.rpt, hier.rpt and final.rpt. Read [limitations](LIMITATIONS.md) before use.

The four concurrently instantiated cores each use nine DSPs and each coupling unit four. No time sharing, arithmetic pruning or clock overdrive. Four tiles fit with margin, so no larger device study or debug variant was necessary. The wrapper was derived from R01's alternate Basys top. Only the wrapper, declaration order of one 32-bit wire and command block reset differ. The latter changes assertion sampling to a fabric edge to prevent asynchronous program memory control. Reset remains asserted through many edges. Diffs live beside the source list.

## Qualification record

R01 is 77052a3b735d6e2230cb1237698bcab1e388b1b0. All 638 isolated selections, ordered 39-input route closure, 40,877 mapping records, 54 prior audited theorem identities, the NER-05 3,836-file baseline, NER-06 11,874-file baseline and 216 artifacts were checked by existing guards. The baseline sections of results/before.log and after.log match. The 49-tile reference retained +0.038/+0.031 ns, 637 DSPs and 204,927 routed nets at 11.765 ns. Both original prefixes and half fixtures replayed, with the single known simulator path normalization in results/p1final.log. The original fixed-schedule proof, separate row/broadcast checks and sample-only algorithm claims remain confined to the original profile.

The reproducible step oracle calls the original C++ model at side one and two. Seed 601 generates the fixture records. Expectations include coupling scratch, retained or replaced field, bias and phase. The packet checks compare initial readback, each post-command state and every transmitted byte. The accepted run used 128 single-site transactions (184 steps), 1,024 four-site transactions (2,260 steps) and a separate full 8N1 prefix replay. This last case repeats vector zero. Cases cover all eight opcode encodings, extrema, zero and nonzero division, full, legacy and nonlinear coupling, tagged and modulated samples, duplicates of opposite taps, two initial phases, row and column programs, broadcast and half products. Comparator mutations rejected site permutation, a word error, an edge shift, truncation and corrupt output. The first single test development failure was an uncaught malformed-width exception in a deliberately broken test. The comparator now checks width explicitly.

Events are sampled on falling edges after rising updates. I means issue, P is the participant pulse mask and D is done with all packed states. The pin-level serial trace verification/digital/0FHcv7.events gives issue 1160752 and done 1160894. The elapsed difference is 142 clocks, including five four-clock handoffs and two groups of 21,20,20 clocks. The single case takes 69. The 142 clocks correspond to 2.84 microseconds at the design frequency, excluding all transport. Neither value is a physical measurement. The byte traces are 4FAEP8.events and jVHKME.events. results/boot.log records idle and 04010000 on a separate RTL serial read.

[H01 Lean source](../formal/H01.lean) imports the frozen Machine definitions using the pinned 4.19.0 compiler. Twelve theorem axiom reports in results/proof3.log use subsets of propext, Classical.choice and Quot.sound. See results/checks.log for the six SymbiYosys tasks and simulation summaries. A post-synthesis functional XSim attempt timed out at 180 seconds before signature validation. A separate 75 microsecond run of that snapshot observed LOCKED high, reset still asserted, TX high, LD0 low and button released. No netlist readout or SDF result. No full-size netlist rerun.

The release fit used 142.38 s elapsed and peak process RSS 2,422,140 KiB. The bounded H01 netlist run used 1,783,308 KiB peak process RSS. Individual capped runs used 8 GiB maximum, no swap, two CPU equivalents and a 16 GiB scratch free-space check. Approximately 39 GiB remained free. No historical cleanup, commits, pushes, profile cutover or external source submission.

## Physical boundary

JTAG configuration succeeded once. The owner observed LD0 blinking. All twelve initial live cases passed, ten changing phase, with a median host interval of 95.977 ms. See [physical evidence](../verification/physical/README.md). No repeat configuration or power cycle was performed. The physical runner stores raw bytes, UTC, host durations, hashes, decoded states and failure records. It checks the verified vector digest, explicit port, response sizes, status, lane order and each expected reply. A pseudo-terminal test exercised the framing comparator without accessing a USB device. No board-side compute counter is present.

## Physical regression on 2026-12-21

The owner confirmed a center-button reset and normal heartbeat before each follow-up. All three startup reads matched the signature, capabilities, idle status, zero count and 16 zero lanes. One configuration and two button resets yielded 1,112 transactions covering 1,000 distinct fixture IDs. The first 12 and first 100 replayed byte for byte under seed 601. There were no observed transaction failures, mismatches or timeouts. No fault recovery or independent reconfiguration was exercised.

|Session|Passed|At least one phase changed|Summed host seconds|Median ms|p95 ms|Maximum ms|
|---|---:|---:|---:|---:|---:|---:|
|Load|12/12|10|1.152|95.9772|96.0862|96.0862|
|Reset 1|100/100|81|9.597|95.9712|96.1363|96.2317|
|Reset 2|1000/1000|826|95.971|95.9750|96.1201|96.2529|

The final run comprised 663 ALU, 111 column prefix, 109 broadcast, 108 row, four directional, three half-weight and two short controls. The fixture describes 2,208 steps. The physical observations cover UART completion and all final lanes. Internal barrier timing remains a digital verification result. The final host interval ranged from 95.6753 to 96.2529 ms including setup and readout. Median summed packet exchange time was 83.027 ms. Startup checks are excluded.

[Physical profile](../verification/qualification/physical-profile.json) · [Offline audit](../results/physical-summary.log) · [Final protection check](../results/finalprotect.log)

The owner reported the PCB revision unknown. Fourteen gates pass within the ledger scopes. G03 remains blocked pending a revision marking and matching board reference. No further device write is needed to resolve identification. The final R01 and historical check matched results/before.log exactly after removing the runner envelope. No canonical cutover or change to A200T qualification occurred.

[Gate matrix](../verification/qualification/gates.csv) · [Reproduce](REPRODUCE.md) · [Recovery](RECOVERY.md)

Recommended next verification work is a bounded equivalence check for the synchronous command reset through program upload and readback. The RAM-control warning motivated a semantic change, and current sampled tests do not cover every reset boundary.
