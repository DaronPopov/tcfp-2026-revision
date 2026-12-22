# First-access investigation

Original ~/TCFP-H04/R2/physical/raw/cold1.jsonl records an owner power
cycle then volatile JTAG. STAT 501079fc. Monotonic ns open marker
24463211023765, write 521d at 24463213430322, queued 24463213441188,
first read 24463226715770, end 24463226718616. Six aggregate bytes
000004010000, exact signature required 04010000. Failure before V or M.
Individual OS read sizes, pin levels, parser state and bridge arrival
times unknown. The later diagnostic is tied to the same SHA by its runner
and R2/diagnostic/raw/replay.jsonl, not by a cryptographic readback.

## Observation

Owner approval call_dcf2b70616cd4e7599c94dbe5347ec4d. Cold W0 passive on
interface 01, no explicit control-line toggles, modem bits after open
show DTR/RTS set. Driver transitions at open/close unobserved. Owner
power switch confirmation call_95378d3ca98340649202c8203f5d4114. Zero
length read and EIO on termios restoration at 21:43:05.831 UTC. Device
disappeared. W1, enumeration and bytes before reopened W2 inaccessible.
See enumerated and cold.jsonl. Capture resumed 21:43:15.975.
No bytes in the 250 ms before starting JTAG. Throughout this document
timestamps of bytes refer to completed host reads only.

See windows.txt, returned and powered JSONL and binary. On the two
historical loads first chunks arrived 80.899 and 81.212 ms after the
respective programming command markers. Both contained 89 zero bytes
in total, with 41190 and 41192 FF bytes respectively. Last deliveries at
10.647 s, before loader return. No UART write in either run. W4 includes
STAT and thread completion, not an observed PLL transition. W5 stopped
before W6 by design after each burst. Control increased the storage cap
from 64 to 512 KiB. A close/open control then returned exact signature,
status, epoch 1 and repeated calibration. Owner reset call_c95254228b70485fa1ca0ef9f4c28fdc
with handle retained gave quiet input and calibrated epoch 2. No H04
compute issued. Opening before configuration changes H04's sequencing.
There is no direct replay of its unobservable unopened interval.

## Fault tree

* Configuration-associated host bytes demonstrated twice. Neither a host
  request nor power removal is necessary for this observation. A reply
  decoder alone cannot explain passive bytes. Reopen alone and warm reset
  were insufficient to reproduce them. One trial each is weak exclusion.
* FTDI/driver buffering remains plausible for H04's prefix. Latency setting
  16 versus the old 2 ms guard does not reveal the age of a byte. A saved
  leading prefix at W6 remains fatal. The old six-byte reply is not the
  same observed sequence as either passive burst.
* After ownership, B18 enters the RX synchronizer, then byte-valid/error,
  parser and resp_pending, tx_start, uart_tx and A18. See h01.v,
  tcfp_cmd_interface.v and the /io/ files in profiles/H05-R/sources.
  H02 used reset RX. H03-R held RX and parser under epoch admission.
  H04 restored independent transport. R2 initializes epoch during settle.
  The H02 epoch-zero frame, H03 silence and D1 exhausted FFFF3FF4 remain
  separate. D1 sampled two matching status words bracketing an epoch read,
  not simultaneous probes. Its invariant excludes ordinary RTL transitions,
  not startup corruption, measurement error or unknown electrical conditions.
* Fabric TX resets high, shifts 8N1 at 434 clocks/bit. The reset model
  predicts no frame without a launch. RX noise, stale parser state, output
  enable transitions, bridge behavior and physical line levels are not
  observed in these intervals. No ILA clock during reconfiguration was
  established. No pin-level attribution or claim that FPGA RTL emitted zeros.
  An independently authorized external trace distinguishing TX voltage
  from bridge output would sharpen this boundary.

Board context only, Digilent manual rev C, 2019-07-10 pp 2–3 and 7
https://digilent.com/reference/_media/reference/programmable-logic/basys-3/basys3_rm.pdf
Actual PCB revision still unknown. Active host uses Linux FTDI and
openFPGALoader rather than an auto-selected Ferrite UART.
