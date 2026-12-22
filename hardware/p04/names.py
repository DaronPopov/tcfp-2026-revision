"""Only remove redundant Verilog escaped identifier delimiters. Do not edit data."""
from pathlib import Path
import sys,re
s=Path(sys.argv[1]).read_bytes()
t=re.sub(rb'(?<=\()\\\\([^ ()\n]+?)\\ (?= +\(T0 )',rb'\1',s)
assert re.findall(rb'\(T0 .*',s)==re.findall(rb'\(T0 .*',t)
Path(sys.argv[2]).write_bytes(t)
