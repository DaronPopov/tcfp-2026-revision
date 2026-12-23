# TCFP · spatial computation with fixed-point tiles

[G01 · Computational geometry](research/g01/README.md) found about 15% less modeled on-chip energy with eight ports on a cyclic alarm when work ended at the last reply. The advantage disappeared under fixed arrivals. Early stopping remained faster. [TR-019](docs/pdf/TR-019.pdf)

[P04 modeled energy](research/p04/README.md) found higher energy per completed stream than early stopping.

[P03 integrated event processing](research/p03/README.md) met the digital timing targets. Early stopping was faster than selective propagation.

[P02 timing closure](research/p02/README.md) · Both registered cores met their timing targets. Pipeline latency exceeded the CPU and P01 retention budgets.

[P01 experimental RTL](research/p01/README.md) reduces propagation cycles. Both out-of-context timing targets failed.

[A08 · Dynamic dependencies](research/dynamic/README.md) finds a CPU maintenance bottleneck on 7×7 rings. Frozen propagation costs more even with free transport.

[Does keeping state on the array pay off?](research/bounds/README.md) See the [P01 decision](research/bounds/decision.md).

[Score later calibration targets from two moments](algorithms/spatial/moments/README.md) · [Results and cost comparison](research/moments/README.md)

[Try multichannel screening](algorithms/spatial/features/README.md) or see [which pair tests a spatial summary can safely eliminate](research/features/README.md).

[Run two resident pipelines](algorithms/spatial/resident/README.md) to see how one scan feeds the next and how a filter consumes its own intermediate grid. [Compare against native CPU execution](research/resident/README.md).

**Updating an existing result?** The completed direct prefix retains the parent contribution at each tile. [Try a prefix repair](algorithms/spatial/reuse/README.md) or see [when fewer simulated cycles save little transfer traffic](research/reuse/README.md). [A03](research/movement/README.md) tests how much of that traffic the existing controller can avoid.

A TCFP program gives every tile the same instruction. Each tile has its own phase, field, coupling and bias. It samples its four periodic neighbors, combines their phases in a fixed order and updates local state. The next command waits for all tiles.

![One tile receives sampled neighbor phases and a common command. Its receipt contributes to the array barrier.](docs/figures/tile.svg)

The **7×7 processor is a digital reference**. A separate **2×2 Basys 3 implementation has run physically**. On that smaller grid north and south coincide, as do east and west. The new algorithms below were measured in digital simulation on both profiles.

## Two instructions, two ways to use the grid

Multiply phase by a local field. Then add the freshly sampled coupling to bias. A zero field cuts outgoing dependencies for the next sample. With the cuts in the right places, a fixed number of rounds erases the effect of arbitrary initial phases while preserving the answer carried by the biases. This is **finite forgetting**.

- **Packed scans.** Cut after rows 2 and 6. Four rounds produce two independent ordered prefixes in each of seven columns, even when additions clip.
- **Path sums.** Cut the last diagonal band and sample north and west. A unit input can reach a receiver by more than one path.

![Two paths from (0,0) arrive at (1,1) through distinct parents.](docs/figures/paths.svg)

*First three settled ranks on the 7×7 grid, with one unit bias at the origin and zeros elsewhere. The receiver counts both paths. A rectangular sum would count the input once.*

## Run the example offline

~~~bash
python3 -B algorithms/spatial/example.py
~~~

Python alone prints both layouts and checks each against a topological reference from two different initial states. [Reproduce the evidence](REPRODUCE.md) for controller tests, Lean proofs and the historical replay.

[Algorithms](algorithms/README.md) · [Machine and source](architecture/README.md) · [Proofs](formal/registry/README.md) · [Evidence](verification/README.md)

[Status](STATUS.md) · [Technical papers](docs/README.md) · [Research history](research/README.md) · [Priorities](ROADMAP.md)
