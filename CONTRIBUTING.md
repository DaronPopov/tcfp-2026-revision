For R02 use [offline reproduction](REPRODUCE.md). The historical R01 procedures below assume the original source layout. Check the R01 seal against commit 77052a3.

# Reproduce locally

Use Bash on the original Linux host with a working user systemd manager, cgroup v2, GNU time, flock, Python 3.14, Git, CMake, GNU C++20, Icarus and the retained Lean/Lake dependencies. Read [recovery](research/archive/README.md) first. Commands below run from the stated directories. Preserve assertions. Do not run a historical driver in its protected checkout.

## Verify and stage

~~~bash
set -euo pipefail
umask 077
cd /home/daron/TCFP
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c manifests/R01.sha256
python3 tools/reproduce/verify.py
python3 tools/reproduce/integrity.py
python3 tools/reproduce/freeze.py
stage=$(mktemp -d "$HOME/TCFP-replay.XXXXXXXX")
cp -a /home/daron/TCFP/. "$stage/"
cd "$stage"
python3 tools/reproduce/target.py
~~~

The last command reconstructs the original Vivado input layout temporarily. Source the selected files through the ordered closure. The imported report Tcl expects the original relative paths, so never source it directly from hardware/vivado. The exact historical flow and limitations are in [NER-06 REPLAY](../tcfp-revision-2026/NER-06/REPLAY.md) and [NER-04 run metadata](../tcfp-revision-2026/NER-04/build/final/run.json). No Vivado run is necessary for R01.

## Rebuild theory and documents in the stage

~~~bash
bash tools/reproduce/run tools/reproduce/lean.sh
bash tools/reproduce/run tools/documentation/extract.sh
sha256sum -c results/first-env.sha256
bash tools/reproduce/run tools/documentation/build.sh
~~~

The proof run creates fresh project directories, using a private dependency cache copied from the frozen Lean cache. It builds both packages, checks manifest stability and compares the original audits and executable word grids. The extractor consumes the most recent successful proof stage. Registry generation precedes the TeX builds. render.py owns the atlas, equation macros, families and trace. guide.tsv contains curated summaries. The report body, notation.tex and bibliography inputs are editable. Inspect the PNG pages at the first output path printed by the document run. PDF trailer IDs vary, so keep each regeneration as a separate delivery.

The verified local TeX environment uses LuaHBTeX and private TeX Live files, fonts, pdffonts, PyMuPDF and Pillow. See [tool record](third_party/README.md). The existing scratch installation suffices. provision.sh records how the external packages were acquired for this host. It uses network package repositories and is excluded from the offline procedure. Recreating that scratch installation elsewhere requires the recorded versions. Preserve the original packages and tool licenses.

## Replay transactions and certificates

~~~bash
bash tools/reproduce/run tools/reproduce/regress.sh
bash tools/reproduce/run tools/reproduce/certificates.sh
bash tools/reproduce/run tools/reproduce/extra.sh
(cd /home/daron/tcfp-revision-2026/NER-06 && python3 -B tests/evidence.py)
python3 tools/reproduce/integrity.py
python3 tools/reproduce/freeze.py
~~~

The first script stages sibling relationships and invokes original CTest, study, grid and event checkers. The second and third compile independent local replay binaries and DRAT-trim from the frozen revision. They reuse the retained AIG. No new SAT search or netlist simulation occurs. Each capped job is serialized, stops at 1,200 seconds, allows 6 GiB without swap and at most 150% CPU, and requires more than 12 GiB free on the scratch filesystem. The lock coordinates R01 runs only. Keep disk-backed scratch available for successive stages. Do not run with a scratch path inside protected roots.

## Windows reading and optional native model

PDFs, JSON and CSV are portable. PowerShell can verify an individual copied report with the command below and compare it to the release list. The original emulator has an MSVC branch. The optional build example requires CMake and a C++20 toolchain. Windows execution was not tested. The full proof and evidence workflow remains Linux-specific.

~~~powershell
Get-FileHash .\docs\pdf\TCFP-TR-003.pdf -Algorithm SHA256
$build = Join-Path $env:TEMP ("TCFP-" + [guid]::NewGuid())
cmake -S .\software\emulator -B $build
cmake --build $build --config Release --parallel 1
ctest --test-dir $build -C Release --output-on-failure
~~~

## Maintenance

Keep selected sources byte-identical for R01. Use new component revisions and separate run directories for changes. Preserve negative fixtures, explicit clocks and held-out definitions. Reuse a statement ID only with its original meaning and qualify historical variants by package revision. Retain failed attempts separately. See [change rules](CHANGELOG.md). No commit, cutover or distribution is implied.
