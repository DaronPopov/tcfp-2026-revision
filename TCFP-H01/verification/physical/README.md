# Physical observations · H01-2X2-r1

The owner approved one volatile load of the exact SHA-256 in manifests/candidate.sha256. The exclusive target check located USB serial ending A297 with one 0x0362d093 JTAG device. The 1797882523945406271-configure.jsonl record includes the command, bitstream header, progress, DONE and subsequent independent STAT query (0x501079fc). EOS, INIT, GWE and DONE were high, CRC and ID errors absent, overtemperature clear. The owner confirmed normal LD0 blinking. No flash command, reboot or repeated load occurred.

The UART adapter used explicit FTDI interface 01 at 115200 8N1. The first live session read 04010000 at 1D, 00ff0200 at 1C, zero status, zero count and a zero four-site grid. The first 12 transactions passed. The first two used phase grids 17 and −77 with row-major biases MAX, MIN, 1, −1. Both produced MAX, MIN, MAX, MIN. Short controls with zero bias produced 0,0,1,1 and 0,0,2,2. Broadcast repeated −585842905 and 935346908. Halving −1,0,−3,3 produced −1,0,−2,1. Separate all-minus-one and all-zero cases stayed fixed. The four direction tests returned 13,14,11,12 for N and S and 12,11,14,13 for E and W.

Each JSONL starts with the target, hash, host, seed, baud and nominal clock. The adapter stores expected bytes before each transmission and raw received bytes before lane parsing. Recompute summary from the H01 root with python3 verification/physical/analyze.py. Host timing includes six exchanges, guard waits, readout and logging. Exchange sums omit interpacket waits. Neither measures internal FPGA cycles. Case IDs are shared across repeated sessions. No internal tile probes, oscilloscope measurement or external latency instrumentation were used.

After two owner-confirmed center resets the 100 and 1,000 transaction runs passed. All three sessions returned identical bytes on overlapping cases. For example, row fixture 28 changed phases from −713586835, 216469761, 1116473112, 51162067 to −1065083960, −56552628, −1142907011, 857255329 in both longer sessions. The final run received 137,000 program reply bytes excluding startup. The owner could not identify the PCB revision. No more programming is authorized.

Offline verification from the H01 root requires ordinary Python with assertions enabled. Both comparisons should exit zero.

~~~bash
set -o pipefail
python3 verification/physical/analyze.py | cmp - results/physical-summary.log
python3 verification/physical/record.py unknown | cmp - verification/qualification/physical-profile.json
~~~
