# Research and failure index

[G01 · Computational geometry and topological propagation](g01/README.md) · [Gates](g01/gates.md) · [Reproduction](../hardware/g01/README.md)

[P04 · Trace-driven energy](p04/README.md) · [Gates](p04/gates.md)

[P03 · Integrated events and sparse execution](p03/README.md) · [Gates](p03/gates.md)

[P02 · Timing closure and pipelined propagation](p02/README.md) · [Gates](p02/gates.md)

[P01 · Event-driven spatial dataflow](p01/README.md) · [Gates](p01/gates.md)

[A08 · Dynamic dependencies and P01 decision](dynamic/README.md) · [Qualification](dynamic/gates.md)

[A07 · Pre-residency and architectural bounds](bounds/README.md) · [P01 decision](bounds/decision.md) · [Ledger](bounds/gates.md)

[A06 · Sufficient spatial representations and resident data reuse](moments/README.md) · [Evidence ledger](moments/gates.md)

[A05 · Channel screening](features/README.md) · [Synthetic inputs and benchmark](features/method.md) · [Proof and qualification ledger](features/gates.md)

[A04 · Resident computation](resident/README.md) · [Workload cards](resident/cards.md) · [Proof and qualification ledger](resident/gates.md)

[A03 · Incremental validation and data movement](movement/README.md) · [Qualification and proof scope](movement/gates.md)

[A02 · Spatial state reuse](reuse/README.md) covers streaming edits, failures, costs and [qualification](reuse/gates.md).

Start with the [spatial results](spatial/README.md) for the original A01 claims. The records below preserve what was known at each milestone.

|Question|Where the evidence lives|
|---|---|
|How did the digital reference evolve?|[NER-01 through NER-06 inventory](../manifests/historical-index.json), [archive and recovery](archive/README.md), [R01 engineering report](../R01.md)|
|What changed on hardware?|[R02 report](../R02.md), [eleven profile manifests](../hardware/profiles/README.md), [preload gap](../R02-LEDGER.md)|
|What went wrong?|[H02 epoch zero](../TCFP-H02/docs/STARTUP.md), [H03 UART silence](../TCFP-H03/REPORT.md), [H04 unready state](../TCFP-H04/REPORT.md), [R2 leading bytes](../TCFP-H04/R2/STATUS.md)|
|What remains unresolved?|[H05 reconnect correction](../TCFP-H05/qualification/R.md), [checkpoint](../TCFP-H05/REPORT.md), [observation gap and rejection](../TCFP-H05-resume/STARTUP.md), [continuation](../TCFP-H05-resume/REPORT.md)|
|Which algorithm hypotheses failed?|[Negative witnesses](spatial/holdout.json), [rejected schedules](spatial/search.json)|
|Why are the historical paths retained?|[Retention review and recovery](retention/README.md), [organization ledger](retention/gates.md)|

The six pass directories retain original local path conventions. For a chronological walk, use [H01](../TCFP-H01/README.md), [H02](../TCFP-H02/README.md), [H03](../TCFP-H03/README.md), [H04](../TCFP-H04/README.md), [H05](../TCFP-H05/README.md) and [continuation](../TCFP-H05-resume/README.md). No prior operator authorization can be reused.
