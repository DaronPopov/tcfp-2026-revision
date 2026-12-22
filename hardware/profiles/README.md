# Implementation catalog and failure index

The first column links to manifests. Each revision hashes the ordered JSON list of repository paths and file SHA-256 values. Artifact digests bind constraints, build records and available images separately. Absolute paths inside historical source lists describe the original workstation. The manifest paths resolve from the repository root.

|Profile|Evidence and decision|
|---|---|
|[A200T-P1](A200T-P1.json)|[R01](../../R01.md) froze a 49-tile processor. The remaining rows cover four-tile targets only.|
|[H01](H01.json)|[First physical regression](../../TCFP-H01/README.md) covered 1,000 distinct IDs. [Preload gap](../../R02-LEDGER.md) affects four historical files.|
|[H02](H02.json)|[Cycle instrumentation](../../TCFP-H02/docs/H02_REPORT.md) and [rejected epoch zero](../../TCFP-H02/docs/STARTUP.md). No evidence of power removal in that rejection.|
|[H03-R0](H03-R0.json)|[Rejected route](../../TCFP-H03/qualification/R1.md). The original working slot was reused. The [reconstruction rules](../../TCFP-H03/REPRODUCTION.md) preserve the earlier review Tcl.|
|[H03-R](H03-R.json)|R1 loaded. [Two unanswered reads](../../TCFP-H03/REPORT.md) prevented calibration and computation.|
|[H03-C](H03-C.json)|C1 reduced inter-command delay in [simulation](../../TCFP-H03/analysis/digital.csv). No physical image.|
|[H04-R](H04-R.json)|[Recovery](../../TCFP-H04/REPORT.md) first re-established H02 after reset. R returned 48340400 even after reopen and reset.|
|[H04-D1](H04-D1.json)|[Diagnostic reads](../../TCFP-H04/diagnostics/README.md) exposed a fault state. The physical trigger remains unknown.|
|[H04-R2](H04-R2.json)|[Lock settling](../../TCFP-H04/R2/README.md) restored computation. [Cold signature failure](../../TCFP-H04/R2/STATUS.md) preceded a separate diagnostic replay. The [failed source delta](../../TCFP-H04/R2/manifest/failed.diff) preserves an earlier rejected build input.|
|[H05-R](H05-R.json)|[Bounded baseline](../../TCFP-H05/qualification/R.md) retains the first reconnect failure and corrected host expectation.|
|[H05-C](H05-C.json)|[Checkpoint](../../TCFP-H05/REPORT.md) and [continuation](../../TCFP-H05-resume/REPORT.md) belong to the same image. [Reset chronology](../../TCFP-H05-resume/STARTUP.md) preserves the timeout and epoch rejection.|

## Earlier research

[NER archive](../../research/archive/README.md) and [historical inventory](../../manifests/historical-index.json) cover NER-01 baseline recovery, NER-02 repairs, NER-03 emulator, NER-04 precision selection, NER-05 mathematical foundations and NER-06 bounded verification. [Migration records](../../manifests/migration-map.csv) connect the original paths to R01. Use the [architecture contract](../../architecture/README.md) and [algorithm catalog](../../algorithms/README.md) alongside these records.
