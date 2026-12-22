# R02 qualification ledger

22 December 2026 · private consolidation through H05 · Daron Popov

The owner authorized publication with the four unavailable H01 preload versions recorded below. The historical failure remains visible. No other checksum exception was granted.

|Gate|Result|Evidence|
|---|---|---|
|Research discovery|PASS|[Chronology](hardware/profiles/README.md) covers the NER archive, R01, H01–H05 and continuation. Preload exception below.|
|Historical delivery integrity|PASS|NER integrity audit and R01 at 77052a3 passed. [Hardware checks](results/r02/history.txt) cover final deliveries, historical inputs and external builds.|
|H01 preload reconstruction|FAIL|108 of 112 verified. Four prior versions unavailable. Both original lists retained.|
|Canonical source integrity|PASS|[P1 closure](manifests/source-closure.json) verified in catalog generation. Historical copies matched their original bytes.|
|Profile traceability|PASS|[Eleven profiles](hardware/profiles/README.md) with ordered hashes and implementation evidence.|
|Formal proof audit|PASS|Canonical Lake build, [22 hardware theorem names](formal/registry/hardware.json) and [trust output](results/r02/trust.txt). No universal translation claim.|
|Digital regression|PASS|[Two simulated resets](results/r02/two.txt) and normalized event comparisons.|
|Physical measurement audit|PASS|[Offline reconstruction](results/r02/replay.txt) matched 1,632 pairs and 63,646 retirements per profile with no observed prediction or output errors.|
|Publication reproducibility|PASS|[TR-006](docs/pdf/R02.pdf) rebuilt twice identically with the R01 environment. Earlier publications preserved.|
|Documentation completeness|PASS|Reader guide, dashboard, algorithm and hardware catalogs, report, roadmap and reproduction guide. Local Markdown file targets resolved on the workstation.|
|Limitation reporting|PASS|[H05 gates](TCFP-H05-resume/qualification/GATES.md) retain G04 and G13 as BLOCKED. A200T physical and complete netlist coverage remain open.|
|Size and secret review|PASS|95,836,597 bytes of hardware deliveries before compression. Staged paths and content checked against source archives and scanned for credential patterns. Sealed empty lock placeholders, provenance identifiers and original logs retained. No toolchain or Vivado build tree added.|
|Private synchronization|NOT RUN|Pre-push snapshot. The [read-only receipt](tools/r02/sync.sh) reports this gate after publication.|
|Final local and remote revision|NOT RUN|Report exact SHA and seal verification in the post-push receipt to avoid self-reference.|

No physical action, RTL revision or visibility change formed part of R02.

## Historical discrepancy

From TCFP-H01 run `sha256sum --quiet -c verification/qualification/preload/H01.sha256`. Expected and observed SHA-256 values follow. The delivered files match the final H01 manifest. Later edits are plausible but the earlier versions have not been verified. Preserve both lists.

### README.md

Expected 5cd984be03909227372407e2b77e7bec24808c26ac1ae9814c66b717b817fe71

Observed 4ff6260dbd0f872f99b45ab8736123b0dfe3aaa770a1c2cbc3ab4a42f9788331

### docs/H01_REPORT.md

Expected ec82f2042ee1cb9de55d76969ac5dd576e44dea24567c125df1871cfb47dac94

Observed 1a19914e15942df2464f4fc591dfef859e51bce030f0ded764e9cff5b05d7c69

### tools/ferrite/history.jsonl

Expected dd8060d3f5705d4631b76634350737d696d539facb8c98b98f4d9ede58e0353b

Observed 30a5d9d7384f899ba92de051dc43156b63179a733d7b2bf8d5beb9a7edd953ce

### verification/qualification/gates.csv

Expected c920b0a8e9825af0e7d68eda175239edf280da9c7e7dcf293d360f16ec31407d

Observed 246d84485036adc9a9b0240560c329169101cef2c2d751ca18e634e18f8e2855
