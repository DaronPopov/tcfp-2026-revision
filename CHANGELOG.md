# Private revision record

R01 · 2026-12-21. The project repositories had no version tags for these components. Initial independent catalog labels leave historical P0/P1/P2 profile and NER names intact. See [component identities](manifests/releases.json).

|Component|Initial identity|Next revision trigger|
|---|---|---|
|Architecture|TCFP-ARCH-0.1-draft|State or computation changes|
|Instruction set|TCFP-ISA-0.1-draft|Encoding or observable protocol changes|
|Implementation|TCFP-RTL-0.1|Any implementation change including equivalent RTL|
|Theory|TCFP-FORMAL-0.1|Model, statement or proof maintenance|
|Software including mapping|TCFP-SW-0.1|Implementation or ABI changes|
|Target|TCFP-A200T-P1|Distinct part or elaboration gets its own record|
|Documents|TCFP-TR-001 through 005 r1 and 002 Atlas A r1|Exposition, equations or evidence revisions|

TCFP-ALG-family-01 fixes program semantics. TCFP-EXP-NER-nn preserves each historical experiment. TCFP-Q names identify evidence groups in releases.json, shortened to Q in claims.csv. Allocate a new suffix for a new run. R01 checks have separate results. No global hardware revision follows from a research run.
