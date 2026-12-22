# Spatial algorithm guide

[A08 · Ranked propagation and cyclic reachability](spatial/dynamic/README.md)

[Resident workloads v1 · A07](spatial/bounds/README.md) covers offset correction, trajectory statistics and a delay bank with sparse external events.

[M061 v1 · signed sums and energies](spatial/moments/README.md) supports later calibration queries from a serialized summary. [Proof and terminal observations](../research/moments/gates.md)

[Channel energy and safe pair screening · A05](spatial/features/README.md) streams multichannel windows through fixed grids and builds parallel pair ranges on the host.

[Resident pipelines · A04](spatial/resident/README.md) run two clipped scans or a two-hop detail filter without exporting their intermediate field.

[Resident prefix validation and fused transfers · A03](spatial/reuse/movement/README.md) checks every returned tuple once and reuses the existing Z command.

[Incremental repair · A02](spatial/reuse/README.md) compares full replay, propagation from retained phases and host seeding from retained coupling. [Paired results](../research/reuse/paired.csv)

[Run the two-word example](spatial/README.md) · [Registry v1](spatial/registry.csv) · [Candidate cards](spatial/cards.md) · [Digital comparison](../research/spatial/README.md)

Choose **split** for independent clipped segments, **cone** for directed path multiplicity, or **reach** for a Boolean answer. Use **signed** for a staggered recurrence with floor rounding. The historical table below uses the original three-word scans.

# Algorithm catalog

For the 49-tile digital machine start with [programs](registry/programs.csv), [cases](registry/cases.csv) and [TR-003](../docs/pdf/TCFP-TR-003.pdf). A boundary mask removes one wrap dependency. Ordered saturation matters at every addition. Seven rounds forget the initial column. The four-tile recurrence needs two rounds. Neither result asserts convergence for arbitrary cyclic weights.

The physical [fixture list](../TCFP-H02/algorithms/2.json) is indexed from zero. Join fixture IDs to [measurements](../TCFP-H05-resume/analysis/matched.csv) and use session and sample to find [command words](../TCFP-H05-resume/C/analysis/commands.csv). The first six details are observable.

|Family|Unit of work|Interpretation|
|---|---|---|
|alu|One command|Opcode 0 adds, 2 multiplies and 4 divides. Divide latency varies.|
|broadcast|Two commands|One continuing gap|
|prefix and row|Six commands|Two three-command rounds, five gaps|
|prefix0x256|Fixture 1043, words 044a, 042b, 04c8 repeated 256 times|768 retirements, 767 gaps, 30 repetitions within one replay|

See [all groups](../TCFP-H05-resume/analysis/distributions.csv) for repeat factors, sample counts and tails. A command can involve several tile receipts.
