# A02 study design · fixed before trial

R02 hardware, A01-ORG checkout c5cc078b80452f02b82992c871fc71fb4d143616. Use unchanged 044a,04e8 pairs. Only tag zero with fixed weights, fixed F, full linear lanes, one global step and no busy writes. Observe all four lanes after every version. A single owner controls the idle stream. Side seven uses A200T-P1, side two H05-C. Execute each stream in order without resetting between versions. Use the same initial configuration, program staging and full-grid read frequency for all policies. Replay failures are disqualifying. No device operations.

## Candidates

1. **Resident full** changes bias using whole-tile writes preserving other lanes, then runs the best A01 direct horizon L. Compare every version with a separate full evaluation from zero and a serial rank-order specification. Also price fresh full-grid reload separately.
2. **Propagation** makes identical edits but issues H pairs where H counts vertices on the longest downstream path from an edit, zero for no edits. Use the full schedule on ties. No host output arithmetic.
3. **Seeded propagation** loads the edited phase as sat(previous C + new b) with unchanged field and C. Try H−1 pairs, floored at zero. Charge a host add and clip per changed bias. This requires previous coupling to be valid, even if the previous phase looked right. No empty program upload or zero-repeat descriptor. Each version queries all tiles.

Compare both shorter schedules for the complete primary stream and the seeded schedule versus resident full elsewhere. Objective is correctness of the next full state, then minimum guaranteed pair count within these templates, then wire bytes. Crossover estimates conditional on serialization and host costs. No arbitrary site enables. An untrusted previous representation forces a complete reinitialization from the authoritative new biases on a known idle compatible target. Invalid targets or unrepresentable inputs must be rejected.

## Locked tests

Per side test all row positions in one prefix column, a null edit, repeated edits with signed extrema, overlapping and independent edits, one dense replacement, a forced stale-version fallback and four held-out random batches. Include seven-site MAX,1,−1 and its lower-bound analogue. Split includes two-segment simultaneous and separate trials. Cone covers every rank and overlapping parents. Boolean cone adds and deletes sources. Signed staggered cases exercise raw negatives and floor boundaries. Seed 20261223 plus side, held-out after deriving the policy. Separate model suite enumerates all 16×16 binary old/new bias pairs per two-site layout using endpoint values. Negative tests include a stale coupling, field and configuration, wrong mask, missing round, unsafe delta and cancellation. SMT uses the fixed unit graph, bit-vector saturation, both sides and at most 15 seconds per query. No timeout counts as a proof.
