# H01 operating card

Only the owner can approve each volatile configuration. Match the board label and PCB revision, power and USB data connection. Confirm no other client or external wiring, normal temperature and a unique expected target. JTAG IDCODE establishes the device family, not the PCB revision, speed or package. Reject any ambiguity. Use the local Linux workstation. Do not change jumpers, voltage or flash.

The reviewed [Digilent manual](https://digilent.com/reference/_media/basys3:basys3_rm.pdf) covers rev C, [master XDC](https://github.com/Digilent/digilent-xdc/blob/master/Basys-3-Master.xdc) identifies rev B and [schematic](https://digilent.com/reference/_media/reference/programmable-logic/basys-3/basys-3-sch-public-rev-d.pdf) identifies rev D. See manifests/pins and the routed io.rpt. Only onboard W5 100 MHz, U18 active-high center reset, U16 LD0 and J4 serial B18 RX, A18 TX are used, all LVCMOS33. LD0 is the fabric heartbeat, not the configuration DONE indicator. The PLL uses 100 MHz ×10 /20 and BUFG. Two stages synchronize the button and LOCKED. Reset releases after 262144 stable cycles (about 5.24 ms), restarting that delay on bounce. The expected heartbeat is 50 MHz / 2^25. Wait for heartbeat before starting UART.

1. Verify the signed DCP, manifest and device with tools/probe via the capped runner. Inspect tools/physical and software/live.py. The serial-specific openFPGALoader command uses SRAM only. No other image or target is permitted. Obtain fresh approval before invoking configure, even on a reboot.
2. After approval only, from this root run the command below with a new log label. The physical runner checks every hash in candidate.sha256. It rechecks the chain, uses 1 MHz JTAG, writes once and queries STAT. Inspect DONE, startup, CRC and ID status plus the visible heartbeat. Never retry on uncertain status.
3. UART uses the stable by-id link in software/live.py for interface 01. Run test12 after independent confirmation. The first packets verify register 1D, capabilities, zero status/count and four initial tuples before any configuration writes. Program requests then perform config, load, readback, upload, execute and query, all big endian. Every response must match, including all four lanes. Check logs before proceeding.
4. For a new authorized test session press and release only center reset with traffic stopped, wait for heartbeat to resume and verify startup again. Use test100 then test1000 only with stable conditions. Never claim a power cycle from a reset. Stop immediately for unexpected heat, missing heartbeat, serial errors, unexpected state or an occupied endpoint.

~~~bash
python3 tools/ferrite/exec.py newprobe bash tools/run tools/probe
# Separate actions only after the checks and owner approval described above
python3 tools/ferrite/exec.py newconfig bash tools/run tools/physical configure
python3 tools/ferrite/exec.py newtest bash tools/run tools/physical test12
~~~

Inspect results/<label>.exit and matching .log as well as verification/physical/*.jsonl. A Ferrite RPC response alone cannot establish functional success. A changed file, build, device or additional load requires a new review and approval. No helper automatically advances from programming to serial traffic.
