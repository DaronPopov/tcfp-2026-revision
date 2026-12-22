# Spatial candidate register · A01 v1

Pre-implementation commitments, ranked by useful independent outputs, directness, host traffic and proof burden. All proposals use the frozen P1 7×7 and H05-C 2×2 digital profiles. No busy writes, variable host intervention or new modes. All values below are raw signed 32-bit words. The shared harness uploads once, loads and queries all four lanes and reads the grid after a single autonomous batch. Compare all lane values and clocks to C++ and RTL. Reject on any discrepancy. Hold out seed 20261222, endpoints, asymmetric impulses and nuisance pairs until template selection. Explore only one- and two-word repeated bodies over 44a,42b,4c8,4e8 and swapped-source 4b8, in listed order. Screen on a two-site-per-axis north scan with small training values. No extrapolation of minimality.

## 1 · split — packed inclusive segmented scans

Goal: all n² ordered clipped prefixes of b, with independent cuts in each column. Inputs are bias b and field F. Phase and coupling start arbitrary. The last source of each segment has F=0, others unity. A north tap of unity is shared. The historical mask, sample, increment body is the baseline. Try masking then directly adding injected coupling and b. Run L rounds for longest segment L (4 on seven sites split 3+4, 1 on two singletons). Also test unsegmented L=n. Compare with a host running sum restarted after cuts, and parallel per-segment scans with associative addition only under range conditions. Prove the horizon for arbitrary clipped inputs. Demand one-round-short and missing-cut witnesses. A suffix reverses orientation. Exclusive output would require shifting the masked result separately. Read endpoints for reductions. No extra credit for these variants.

## 2 · cone — triangular path sums on periodic diagonals

Goal: all n² weighted path sums with unit path multiplicity in a directed acyclic grid. Use north and west unit taps together, mask outgoing edges at rank n−1 where rank=(row+column) mod n. Preserve F and bias. Predict n rounds of the same two-command body. Compare with a single topologically ordered DP pass and a parallel wavefront. Saturate the two-parent sum before adding bias. Require correct signs, distinct parents on both grids, a binomial impulse response in range and a short-horizon witness. Reject interpreting this as rectangular integral sums or general graph routing. Aim to prove a rank induction common to both cards.

## 3 · signed — fixed triangular recurrences

Reuse split layout with each nonterminal F equal to ±1 or 1/2 in Q16.16. Floor each product, then clip, then add b with clipping. Same L, state and traffic. Compare against a serial affine fold, including negative odd raw values and negating INT_MIN. Real affine parallel composition is insufficient after rounding. Accept only as an extension of the scan, with no separate minimality claim.

## 4 · integral — defer two-pass summed areas

A rectangular integral image requires distinct horizontal and vertical prefixes. A serial or parallel two-pass reference can store intermediates. Our template has fixed shared taps throughout the batch. Switching axes, rebuilding boundary fields and feeding intermediate phases into bias by full host reload would take two launches and a grid round trip. Reject this native template if a diagonal impulse is counted twice. Check order sensitivity even where the mathematical final sum fits. No general impossibility claim.

## 5 · relaxation and selection — negative controls

One retained-field 442 per round can implement a pointwise half map with zero weights and bias. Test raw −1 and zero against ideal contraction. No finite universal zero horizon if both persist. Compare with direct division by powers of two. For arbitrary graph minimum paths, require an actual selectable predecessor and min operation. The template has neither general per-edge gates nor compare/select. A host min per wave pays grid transfers per step. Leave richer encodings open.

## Cone specialization · binary propagation

Before search, add one domain to the cone card. Encode false as zero and true as INT_MAX. Saturating addition then implements OR. Compare all outputs to set reachability on the same rank graph, including a single-source impulse and exhaustive side-two masks. Reject interpreting the construction as shortest path or as arbitrary graph reachability. It uses the same schedule and resource accounting as cone.
