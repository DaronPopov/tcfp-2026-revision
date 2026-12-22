# Second reliability candidate

Parent is H04-D1. Use profiles/H04-R2/changes.diff and manifest/R1.sha256
(R1 here names the first build directory of this variant only).
The only new functional change to startup is a counter clocked by the fabric
and held at zero while synchronized lock is low. It stops at 128. Until
then, each edge with the ordinary stretched reset asserted writes epoch one
and clears exhaustion. This covers a corruption persisting past lock when
the last fault is before the final write. It assumes synchronized loss or
initial absence of lock has been sampled, enough good clock edges during
reset and no later upset. Lock loss ends the host session. A warm button
does not restart lock_age and retains ordinary epoch advancement. A
configuration reset is local to that load, never a persistent identity.

Read-only responses are versioned. Expect 521d -> 04010000, 76 -> d22e2737,
65 -> expected generation, 56 -> 48340501, M tag 48303402. Reject any
mismatch, any stale input or calibration discrepancy. The added probes
execute outside the compute window. See physical/runner.py and records.py.

Run from this directory using the parent's Ferrite invocation convention.
Use new labels and a separate cache for reproduction, with no hardware
jobs. Use tools/{inject,local,bounded,invariant,early,sessiontest,rregress,full}
and compare full.trace with the original H03 full trace normalizing M
tag 48303301 to 48303402. tools/patch.py runs once on fresh copies of D1
RTL only. Installed Vivado products are under ~/.cache/tcfp-h04-r2/R1.
Only R2-specific scripts listed here, implementR, fit, checkroute.py, bitR,
seal.py, run, session, series, their dependencies and analysis/audit.py
apply here. Other helper copies are inherited from the first attempt.

## Scope of verification

results/inject.log reproduces D1 with epoch ffff3ff4 and exhaustion
forced by testbench assignment during unlock and again 64 clocks after
release. D1 preserves the injected state over button reset. R2 gives
epochs one and two. This is a fault model, not the cause of corruption.
The ten-step reset check, local three-step check, full-reset simulation
and mutation tests complement each other. The inductive timer invariant
in results/invariant2.log covers D1 and R2 from declared initial values
in the Yosys transition model. If exhausted, all epoch bits must be one.
It cannot cover subcycle glitches, an initialization violation or board
readout corruption. No independent certificate. This invariant excludes
the D1 observation in the ideal RTL state space.

Retained failures include earlyR (missing testbench output wires),
early2 and statusR (generated queue call extra argument, see manifest/failed.diff).
The corrected source is separately hashed. early3 and status2 are the
replacements. The first invariant command failed because the Yosys frontend
required lowering before chformal. invariant2 uses async2sync as in local.

## Implementation review

Timing checks in results/review.txt use the signed DCP. Positive but very
small 10 ps hold slack at the fast corner is on the row 1 column 0 tile,
s5_next_state bit 72 to curr_state D, one LUT, 364 ps data path including
178 ps routing, 262 ps skew. The sample of five worst timer hold paths
has 42 ps minimum. No failing endpoint, no negative total slack. This
is tool closure for the selected constraints only. No frequency change
or path waiver. Original synchronizers, asynchronous inputs, PLL, matched
XDC and control semantics retained. Diagnostic and R2 reports have the
same DSP packing, RAM and multiplier advisories. The only asynchronous
exceptions on input delays are button and RX to their initial capture.
Recovered timing margins do not establish behavior before lock.
