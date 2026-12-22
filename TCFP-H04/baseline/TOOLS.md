Ferrite stdio MCP is the local exec harness. See tools/ferrite/schema.json,
history.jsonl and baseline JSON for discovery, requests and job status.
Use the recorded binary hash rather than inferring the binary from Git.
The installed TCFP helpers cannot serve as independent judges of this profile's
epoch, snapshot, reopen or explicit endpoint contract. The runner invokes
openFPGALoader with a specific serial for SRAM-only JTAG and uses exclusive
POSIX termios on interface 01. No device selected by enumeration order.
Linux host only. Device identity suffix A297, exact PCB revision unknown.
JTAG identifies device class. H01 board constraints and package selection
are supported by the preserved profile, not independent PCB inspection.
A 100 MHz input drives the 50 MHz nominal PLL output. No external frequency
calibration. XDC false paths are limited to first-stage button and UART
sampling. LED and TX are asynchronous observations with explicit min/max
budgets. CDC reports cannot guarantee analog startup. See results/review.txt,
manifest/builds.sha256 and ~/.cache/tcfp-h04/R1. DSP packing, RAM timing
and wide multiply advisories remain. The narrow +16 ps hold path is internal
tile state. The timer subset minimum is +145 ps. No constraint relaxation.

Digilent, Basys 3 reference manual revised July 10, 2019, rev C, pp. 2–3
https://digilent.com/reference/_media/reference/programmable-logic/basys-3/basys3_rm.pdf
identifies SW16 and LD20 on that revision. This is supporting context
only. Require owner recognition of onboard controls on the actual PCB.
Do not change jumpers. Any manual power cycle can load the owner's
normal boot image before reconfiguration. Do not transmit until verified.
