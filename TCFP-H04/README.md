# TCFP-H04 · private Basys 3 recovery

**Current** · [R2 gates](R2/STATUS.md) · [Measured replay](R2/diagnostic/results.txt) · [Comparison](R2/diagnostic/analysis/matched.svg)

Start with [report](REPORT.md), [gates](STATUS.md), [recovery](RECOVERY.md)
and [offline reproduction](REPRODUCTION.md). The original H02 recovery raw
files are physical/H02-*.jsonl. [Paired H02 observations](analysis/recovered.csv)
and [startup frames](analysis/incidents.csv) are generated from raw records.
Empty H04-R program tables are intentional after rejected startup.

* [Mechanisms and competing explanations](fault-analysis/REPORT.md)
* [H04-R contract](fault-analysis/contract.md) and [source delta](profiles/H04-R/changes.diff)
* [Matched build comparison](analysis/resources.csv) and [tool notes](baseline/TOOLS.md)
* [Diagnostic decoder](diagnostics/README.md)
* [Acceptance targets](qualification/campaign.md) and [ledger](qualification/gates.csv)
* [Local inventory](manifest/delivery.sha256)

Absolute references are private, local and required. Do not run physical
entry points as reproducibility tests. All configuration and reset decisions
require explicit owner authorization. Earlier gate statuses stand.
