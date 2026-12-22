from pathlib import Path
s=Path.home().joinpath('TCFP-H04/R2/physical/runner.py').read_text()
s=s.replace('H04-R2','H05-R').replace('import array','from window import establish\nimport array')
s=s.replace(" jtag('-m'", " load_start=now()\n jtag('-m'").replace(' return stamp',' return stamp,load_start')
s=s.replace('stamp=configure() if fresh else now()','log(runner=sha(__file__),window=sha("physical/window.py"))').replace('   if delay:time.sleep(delay/1000)\n','')
s=s.replace('with uart() as fd:',"""with uart() as fd:
    stamp=establish(fd,tag,kind,delay,log,configure)""")
s=s.replace('  buf+=data','  log(chunk=data.hex(),ns=now(),transaction=j,part=p)\n  buf+=data')
s=s.replace('  os.close(fd)','  os.close(fd);log(closed=now())')
Path('physical/runner.py').write_text(s)
