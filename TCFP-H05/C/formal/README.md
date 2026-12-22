# Proof boundaries

Initialization.lean uses an induction on the deterministic increment
recurrence for natural numbers up to their caps. Its two effective
arguments are elapsed edges after synchronization and elapsed edges after
settle with one additional observation edge. At 272186 the idle ready bit
has been sampled into the snapshot. See results/boot.log for the concrete
off-by-one check from a forced-low lock. The RTL correspondence is by
inspection, not certified translation. Counter bounds preclude wrap for
these saturating segments. Calibration deltas are modular 14-bit differences
under 16384. Initial unlock is sampled before release. No external requests
in this interval. The initial persistent timer valuation may include the
D1 observation. Boot under reset overwrites it regardless of armed. Loss
of lock after startup invalidates the session assumption.

The original H03 Schedule.lean arithmetic is rerun unchanged. See
results/proof.log for each transitive axiom. No new proof of arbitrary
controller or parser correctness. The end-to-end comparisons are sampled.
Yosys direct SAT is not independently certificate checked. See tools/local,
bounded, invariant and idle. The local proof retains HDL initializer
semantics and covers three steps, reset bounded ten, exhaustion checked
by induction. The six-step no-launch check assumes reset first and no
tx_start, directed mutation inverts that assumption at the state logic
and fails. simulation/boot.sv monitors that the integrated parser does
not issue TX or compute during the complete tested idle startup. 4-state
simulation is not a physical pad model. No timing-corner simulation.
