# Recreate H01 on the local Linux host

Read [the report](H01_REPORT.md), [Ferrite notes](../tools/ferrite/README.md) and [operating card](BRINGUP.md) first. This procedure is offline. R01 must remain at /home/daron/TCFP. Use a fresh private working copy for regeneration. Use fresh labels and scratch directories, never reuse a previous Vivado destination. The dropped bg_spawn parent statuses are why the following commands use blocking Ferrite exec. Check every exit file and postcondition before continuing. Do not launch several Vivado jobs together.

~~~bash
umask 077
cd /home/daron/TCFP-H01
sha256sum -c --quiet manifests/H01.sha256
scratch=$(mktemp -d "$HOME/H01-review.XXXXXXXX")
cp -a . "$scratch/"
cd "$scratch"
python3 tools/ferrite/exec.py baseline2 bash tools/run tools/protect
python3 tools/ferrite/client.py exec '{"cmd":"python3 tools/prepare.py"}'
python3 tools/ferrite/exec.py regenerate bash tools/run tools/vectors
sha256sum algorithms/2.json
cat manifests/approved-vectors
python3 tools/ferrite/exec.py verify2 bash tools/run tools/checks
python3 tools/ferrite/exec.py lean2 bash tools/run tools/lean
python3 tools/ferrite/exec.py boot2 bash tools/run tools/boot
python3 tools/ferrite/exec.py p1again bash tools/run tools/p1
~~~

Inspect the generated diffs. Only three H01 source files sit outside R01. The ordered list replaces the two modified files, keeps alternate modules inactive and adds the wrapper last. The original wrapper is read but never elaborated. The simulator substitutes a prelocked 50 MHz fabric for the vendor PLL. The formal script copies the actual tile RTL into scratch and adapts the historical receipt monitor width and side parameters. See results/checks.log and results/proof3.log. The byte test drives the command block directly. The serial test drives pins, and tools/boot uses an independent UART read. The vectors program compiles the R01 step model and independently checks selected identities. The replay seed is 601. Accepted event paths appear in checks.log and are also under verification/digital.

## Implementation replay

Use the fit wrapper with a fresh directory name such as review2 and side 2. It sets up an in-memory project with the explicit ordered source paths, target and constraints. The release flow used Vivado 2025.2 with two threads. Each tools/run invocation checks 16 GiB free scratch and caps that invocation at 8 GiB, 200% CPU, no swap, 1200 seconds. The historical pair and single are diagnostic, and their sources are listed in results/original.sources. The single used results/single-original.xdc.

~~~bash
python3 tools/ferrite/exec.py route2 bash tools/run tools/fit review2 2
~~~

Check the route reports in ~/.cache/tcfp-h01/review2. In a new working copy point the sign, bit and net scripts at that new directory instead of release. Bind the reviewed route.dcp digest to the copy's manifests/route.sha256 using sha256sum from the new build directory. Run tools/sign via the capped runner. It adds the zero minimum output-delay bound to the original maximum, reports both, and saves signed.dcp. Append its hash to the copy's route manifest only after report review. Check both corners, DRC, CDC, methodology and unconstrained paths. The bit script expects an empty bitstream destination in a new workspace. Select a fresh destination in the working copy before invoking it. Do not replace the delivery image or issue programming commands. New images need separate qualification and approval.

The post-synthesis flow in tools/net is optional and independent. The recorded run exported the real synthesized logic and used glbl, unisims_ver and secureip. Simulation exceeded 180 seconds. No timing simulation was run. The external implementation references and hashes are in manifests/builds.json. Fresh Vivado products can differ due to tool metadata. Compare source identities, design reports and behavior. An old approval never transfers across hashes.
