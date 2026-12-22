# Verification routes

[P03 · Composed RTL, formal checks and netlist replay](../hardware/p03/README.md)

[P02 · Registered boundary, pipeline, SAT and netlist replay](../hardware/p02/README.md)

[P01 · Isolated digital tests](../hardware/p01/README.md)

[A08 · Repeated events, deletion witnesses and profile replay](../research/dynamic/gates.md)

[A07 full-state replay, locality proof and performance budgets](../research/bounds/gates.md)

[A06 joint moment replay, collision controls and summary-only boundary](../research/moments/gates.md)

[A05 transformation and threaded result audit](../research/features/gates.md)

[A04 resident application checks and assurance limits](../research/resident/gates.md)

[A03 digital transfer and validation audit](../research/movement/gates.md)

[A02 proof obligations and qualification](../research/reuse/gates.md) · [Replay instructions](../algorithms/spatial/reuse/README.md)

|Claim|Check|Boundary|
|---|---|---|
|Rank removes nuisance state|[Lean extension](../formal/spatial/Spatial.lean) and [axiom audit](../research/spatial/axioms.txt)|Discrete recurrence, ordered saturation|
|A shorter horizon fails|[Support and SMT](../algorithms/spatial/depend.py), [outcomes](../research/spatial/dependency.json)|Two copies of the reduced rank graph|
|Words execute as modeled|[Offline driver](../algorithms/spatial/verify.sh), [per-command evidence](../research/spatial/rtl.jsonl)|Sampled frozen controllers and arrays, byte interface|
|Earlier 21-command proof|[R01 claims](../manifests/claims.csv) and [issue trace](qualification/COMMAND_TRACE.csv)|Fixed schedule, earlier translation assumptions|
|Measured physical timing|[Original gates](../TCFP-H05-resume/qualification/GATES.md), [replay](../tools/r02/replay.py)|H05 corpus only|

[Run instructions](../REPRODUCE.md) · [Algorithm gates](../research/spatial/gates.md) · [Integration gates](../research/retention/gates.md)
