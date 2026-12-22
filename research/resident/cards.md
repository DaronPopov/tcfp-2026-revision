# A04 trial cards and observation contracts

Decisions before candidate evaluation. Fixed grids n=2,7. One input per tile in row-major order. Full signed Q16.16, arbitrary raw 32-bit words. All sites share a command. No comparisons across different output obligations.

* O-final returns n² phases after one application. R1 retains state between two separately confirmed launches. R2 batches through one Y or unrolls for one Z. Both require complete successful replies. Returned tuples include three extra words per tile.
* O-checkpoints (R0) additionally requires the first stage grid at the seam before the second launch. Its useful projection is the new bias for integration and phase for detail. The CPU comparison covers the useful projection at both boundaries. Every output is ordered by row then column.
* O-stream requires a completed result per input version before the next update. Keep the existing A03 prefix streams as controls only. A04 inputs are independent complete loads. No combining versions. The external lab audit inspects all lanes at every issue and retirement in every route.

## Select F1 · finite-record double integration

Compute independent unit-time velocity and displacement histories in n columns from acceleration samples with zero initial velocity and position. Saturate after each addition, update velocity before position. This models a quantized accumulator including overload, without claiming a sensor calibration. Conventional reference uses two serial clipped accumulators per column, O(n²) work and O(n) depth. Output all positions. Use unit north, source cut at last row, duplicate input into phase and bias. Since row zero starts correct, seek n−1 rounds per pass. Deposit last velocity directly in bias for the second pass. Check velocity at the seam and test lost input, short depth, clipping and wrap. Orthogonal summed areas would need changing both direction and cuts. A host can reload new fields and weights between scans, so classify that lowering as hybrid. Reject diagonal substitution because of multiple paths.

## Select F2 · two-hop periodic detail

For a periodic signal grid compute the residual of a local background estimated over exactly two four-neighbor steps. Two hops admit diagonal and distance-two inputs, with path multiplicity. Quarter each raw tap by signed floor before summing. Output saturated original minus this background. This is a discrete filter definition, with no ideal PDE or DC preservation assumption. Keep original in bias, phase in scratch, four shared quarter taps. Try consuming the last sample in subtraction directly. CPU uses two stencil sweeps and final subtraction, linear work and constant spatial depth. Compare aliasing, impulse, signed near zero, saturation, constant and held data. Do not increase depth for throughput.

## Other decisions

* F3 restricted reachability on the ranked graph is already an A01 result. The shortest depth follows the rank. Repeating after settlement supplies no new answer. Arbitrary shortest paths lack this legal min/select lowering.
* F4 contraction does not justify automatic stopping. Test both raw fixed points of a half tap. Select the explicit radius in F2 instead.
* F5 the velocity handoff destroys acceleration. Using its final coupling as an A02 acceleration-prefix seed is invalid. Prefer full authoritative input on each new independent job. A host can still retain the input separately. Y repeats transforms on evolving state with no edit descriptors.

Bound the schedule study to prefix rounds, one mask and add pair per round with either final bias destination or explicit copy, and copy versus direct last stencil consumption. No global minimality. Use ternary 2×2 exhaustions, deterministic impulses and constants, and held signed random grids (seed 40400+n). Digital subset per workload and profile includes impulse, extreme mixture and a held grid. Confirm byte boundaries on both controller closures. Abort on unexplained disagreement.
