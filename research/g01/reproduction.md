# What reproduced

[Commands](../../hardware/g01/README.md) · [Tool versions](versions.txt) · [Records](records.md) · [Protected chain](provenance.md) · [TR-019](../../docs/pdf/TR-019.pdf)

## Independent exports

The first export used git archive of 3458bb207c1c90d929a44d1b28b851623e0f71b5 into ~/.cache/tcfp-g01/fresh/src. It restored the P03 shell and live sessions, generated descriptors and elaborations, ran the implementation-stage proofs and CPU comparison and rebuilt all eight native 7×7 implementations from source. The four keys were NS47, NH67, NS87 and NH87 with both event and early. Each went through the registered peer, STA, routed functional and tool-selected SDF simulations and trace power. A separate run directory kept the original outputs immutable. The postprocessing checks use the final readers on the original files. See [fresh records](fresh.tar.gz) and [paired fields](repeat.csv).

Two further Git index exports ran the full digital driver. The first used ~/.cache/tcfp-g01/rebuild/src, tree c4a005aad5e4543eadd6e021d00fa1821cfbeeed, with 55 files. Its completion, sources, usage and agreement are retained under rebuild in [qualification.tar.gz](qualification.tar.gz). After adding the external audit, the final run used ~/.cache/tcfp-g01/confirm/src, tree dfb34abf33c1ef236fcaf461b0e2ce104be6b7f2. Its [receipt](digital.tar.gz) includes the export tree ID, all 56 source hashes, command driver, digital log and 147 profile receipts. The differences between the two source lists are confined to the guide, archive writer, repeat checker and new external checker. No RTL, proof, stimulus, implementation or activity settings changed between them.

The source hashes bind the code to the released files even if the intermediate index tree is later pruned. This export includes the additional schedule proofs, decoded pin checks, edit matrix and verification-only scans. The 19 final Lean declarations and their axiom audits are listed in the [registry](../../formal/registry/g01.md). The earlier formal output inside fresh.tar.gz is the twelve-declaration implementation snapshot. The first scan pilot in qualification.tar.gz used eight configurations. Use [scans.csv](scans.csv) and run/scans.csv in digital.tar.gz for the final ten, including the two diamond cases. Only the latter contribute to the stated 1,550 scan replies.

The two uninterrupted digital drivers finished with status 0 in 12 min 11.38 s and 11 min 53.77 s respectively. GNU time reported peak RSS of 1,810,684 and 1,820,808 KiB. These are reproduction costs on this host.

All three exports check the 23 sealed P03 hashes, including the side-eight and binary controls. The 999 original mixed transactions at each primary size and the original live Boolean observations are distinct checks. The G01 runs reproduce all 21 paired profile closures, all 42 full transcripts, frame counters, service pools, offer traces and logical synthesis counts. This is a deterministic replay on the same data. It does not multiply statistical sample size. Static graph construction, packed-port decoding and independent oracle checks precede promotion. The native CPU output remains exact, while timing samples and derived CPU ratios vary. The published CPU measurements remain those from the primary campaign.

## Incomplete process receipts

Three outer shells in the first repeat ended with status 143. The original primary runs have their own receipts. No cause for those shell exits was established. Each repeat resumed only after checking the relevant outputs, resource limits and child status. Scripts resume.sh, rejoin.sh, remaining.sh, rejoin-power.sh and remaining-power.sh in fresh.tar.gz record the continuation boundaries.

* The P03 side-eight simulator finished its current job. The resumed driver checked the complete sealed transcript set after the binary control. The later digital export independently reran this sequence.
* The bounded eventNH67 route continued to the end of its Vivado script. The audit checked the tool log, constraints, build and output hashes, min/max timing and subsequent functional and timed simulations.
* The eventNH67timed power batch completed all 12 XPE and 12 text exports. The follow-up audit checked all 12 windows and 49,164 same-name rates. The log reached Vivado exit.

The latter two repeats lack GNU time elapsed and peak RSS and the command exit receipt. Both directories retain an interruption.txt and empty usage file. No replacement value was estimated. No reroute, strategy change or reselection was used for these gaps.

## Determinism at the vendor boundary

All eight repeated implementations have byte-identical build hash lists, XDC, placement tables, routing counts and timing result tables. Their DCP containers differ. The [repeat checker](../../hardware/g01/repeat.py) strips exactly one date field per Verilog, SDF, SAIF or XPE file and compares the remaining bytes. The functional and timing-model Verilog bodies, eight SDF bodies, 392 activity files and 456 XPE bodies then agree. No raw container identity or stability across other placements, tool versions or seeds is inferred.

All 456 parsed rows match exactly, including their graph, input and output identities, durations and power. The largest absolute difference in total nJ was zero at the recorded precision. The repeated rate audit covers 1,471,764 same-name observations. The independent bit transition check matches all seven monitored buses across the 296 functional windows. The extra 24 paced loss traces form a separate sensitivity study and are outside this repeat count. Primary 2×2 and E-S4 route and power reports were reparsed, with no second route for those six pairs.

## Rechecking the archived traces

[external.py](../../hardware/g01/external.py) uses the Git delivery and just the [6,068 external objects](external.sha256) in the local cache. The input objects total 1,288,857,765 bytes, excluding the Git archives. It first checks copies against their digests in a temporary directory. It regenerates P04 validation scripts and reruns the event and response, SAIF normalization, clock and handshake checks from 64 simulator transcripts. Rebuilt index files must match byte for byte, and a second full digest pass checks every regenerated normalized trace. The original files are left in place.

See the [archived-report check](offline-check.txt) and [full raw replay](activity-check.txt). The second half rechecks placements and route records, parses the actual switching files, compares the per-bit functional bus transitions, applies the hierarchy and time negative controls and recomputes energy. Its counts combine distinct procedures and must stay separate from the number of unique histories.

|Procedure|Raw SAIF|Text/XPE pairs|Same-name rate checks|
|---|---:|---:|---:|
|Primary|980|1,140|1,990,723|
|Independent 7×7 repeats|392|456|1,471,764|
|Additional paced loss|24|24|90,108|
|Audit workload|1,396|1,620|3,552,595|

## Document and review

[TR-019 source](../../docs/publications/TR-019.tex) is built by [paper.sh](../../hardware/g01/paper.sh) twice in separate working and cache directories using the R01 distribution and its pinned format. The [document digests](document.sha256) cover the PDF, layout-preserving text and nine 1,100-pixel Poppler page renders. The two PDFs, text files and respective renders match byte for byte. The PDF SHA-256 is 15cdc499ab057f1615c68a2fc3808a67961837ef7f898b4f7a87ecce1b44970a. A visual review covers all nine pages and eight separate SVG plots. Identity applies to this pinned toolchain and source date.

Use [offline.py](../../hardware/g01/offline.py) and the [G01 manifest](../../manifests/g01.sha256) to check the retained records without launching Vivado. To check the larger regenerable objects independently, follow [the scratch inventory instructions](../../hardware/g01/README.md). The new manifest lists the G01 delivery except itself and binds the five revised navigation files to their new contents. Their prior bytes remain in the P04 tree. Archive verification is read-only.
