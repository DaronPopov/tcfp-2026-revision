# Independent target run

Vivado 2025.2 build 6299465 synthesized and routed tcfp_a200t_top for
xc7a200tfbg484-1 from the 39 inputs hashed in ../results/closure.
The original script ran from a new directory under ~/.cache/ner06.
The launcher set general.maxThreads to 2 and preserved the source list,
top, XDC and implementation steps. See ../results/implementation.log and
../results/implementation/checksums. The working root is on log line 2.

|Stage|Setup WNS / TNS (ns)|Hold WHS / THS (ns)|Observation|
|---|---|---|---|
|Synthesis|+2.506 / 0|+0.134 / 0|Estimate before placement|
|Placement|+0.173 / 0|−0.132 / −2.046|57 failing hold endpoints|
|Final routed|+0.038 / 0|+0.031 / 0|No failing setup or hold endpoints|

All 204,927 routable nets routed with zero routing errors. The final
pulse-width slack is +5.382 ns, total negative pulse-width slack zero.
The single clock has period 11.765 ns (reported 84.998 MHz).
The fresh result agrees with the historical +0.038 ns setup margin.
No frequency sweep was performed. The route checkpoint SHA-256 is
`c5acc2767ca1179de686d730c1c084d71427c763cde20650fa2c8bf9fa3e9fd3`.

Synthesis used 113,993 LUTs and 87,271 registers. Final utilization
was 112,636 LUTs (84.18%), 87,352 registers (32.64%), 637 DSPs (86.08%)
and one RAMB18 (half a block RAM tile). No black boxes appear in the
utilization report. The largest post-placement estimated global congestion
regions were 8×8 north and east. Use routes.rpt for actual completion.

## Signoff limits

check.rpt reports no unclocked register pins, multiple-clock pins,
unconstrained internal endpoints, combinational or latch loops.
The XDC specifies only the clock. No board timing model or separate
asynchronous input safety analysis is established. btnC and uart_rxd
have no input delays. Eleven LED outputs and uart_txd have no output
delays in check_timing. The separate methodology report counts 19
TIMING-18 findings. No timing exceptions were added to hide these gaps.

drc.rpt reports NSTD-1 and UCIO-1 critical warnings covering all 20
logical ports. Pin locations and I/O standards are unspecified. CFGBVS
and configuration voltage are missing. The report flags RAM asynchronous
control, DSP pipelining and a rule reporting limit. method.rpt flags
asynchronous drivers, wide multipliers and RAM timing. The internal
timing pass does not clear those findings. No bitstream or board test.

## Waveform and simulation coverage

* The previous serial Verilator test checked all 792 transmitted bytes
  against the command trace (../results/uart.log). The fresh XSim and
  Icarus runs compared both complete command-interface traces to the golden
  data (../results/fresh.log). XSim used the connected modules only because
  the unrelated TLSF controller has an identifier declaration-order error.
  Warnings include differing timescales, implicit prior declaration of
  s4_op_effective_w, and simulator compiler environment LIBRARY_PATH.
  The successful four-state traces have no unknowns in checked fields.
* The 6 GiB cgroups for post-synthesis elaboration stopped xelab at
  the memory boundary twice. Scope logs distinguish these events from
  system-wide exhaustion. The first 32 GiB attempt reached 40 tile modules
  before its 480-second deadline. With --O0 and two compiler workers,
  synth2 built the entire snapshot, peak cgroup use 8.4 GiB. Its 300-second
  XSim run confirmed advancement through 111.001 μs of simulated time
  before timeout. There was no complete protocol result. No failure of
  the computation can be inferred. See ../results/synth2.log.
* The routed functional run (../results/routed.log) used serial.sv with
  NER_RX_SMOKE. Reset is initially high for 30 falling edges followed
  by 20 settling clocks. Drive the original 8N1 fixture, 109 clocks per
  bit, 20 idle clocks between bytes, 5,882 ps low and 5,883 ps high.
  The bench samples internal RX on falling edges without forcing nets.
  It recorded 42 and 07 hex at 12,812,085 and 25,871,235 ps with no RX
  error. At 26,706,550 ps it found exactly two accepts, idle TX, zero
  LEDs and no reply bytes. This only establishes startup and the first
  two bytes. No command launch or prefix readback occurs by that point.

The functional, timed and formal scopes differ. The generated netlists
do not have an end-to-end serial qualification. The standard command
interface result does not establish UART behavior under external jitter.

## Timed attempts

results/corners.log (relative to NER-06) records the routed timing netlist
and both SDF 3.0 exports at 1 ps resolution. Slow maximum used -sdfmax
with slow.sdf and fast minimum used -sdfmin with fast.sdf, each scoped to
/serial06/dut. The launcher requested transport interconnect delays with
zero pulse rejection and did not turn off timing checks. Both xelab
processes completed static elaboration and then hit their independent
1,200-second deadlines (124) before snapshot generation. No timed waveform,
annotation percentage, timing-check coverage or timed startup result is
available. This is an incomplete simulation gate, not a timing violation.
The 32 GiB job cap was not reached. Logs and memory samples are retained.
