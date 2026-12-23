"""Recompute the full activity audit using only delivered files and inventoried objects."""
import gzip, hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
from offline import unpack, equal
from adapt import adapt
import annotation, energy, pace, physical, pin_audit, repeat, switching

KEYS = pace.KEYS + ['ES47', 'NS42', 'NH62', 'NS82', 'NH82', 'ES42']

def restore(d, folder, cache):
    for name in ['profiles', 'work', 'routes', 'traces', 'power']:
        unpack(folder, name, d)
    unpack(folder, 'fresh', d/'fresh')
    unpack(folder, 'pace', d/'pace')
    (d/'tables').mkdir()
    adapt(d/'known')
    # Use independent copies because the P04 reader regenerates normalized SAIF.
    manifest = folder/'external.sha256'
    paths = set()
    for row in manifest.read_text().splitlines():
        digest, name = row.split('  ', 1)
        p = d/name
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        assert p not in paths and p.parent.is_dir() and p.resolve().is_relative_to(d)
        paths.add(p)
        if p.exists():
            equal(p, cache/name)
        else:
            shutil.copyfile(cache/name, p)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, name
    assert len(paths) == 6068
    for r in (d, d/'fresh/run', d/'pace'):
        for name in ['validate.py', 'names.py', 'report.py', 'audit.py']:
            equal(d/'known'/name, r/'drivers'/name)
        if r != d:
            for p in (r/'profiles').glob('*'):
                equal(p/'source.sha256', d/'profiles'/p.name/'source.sha256')
                equal(p/'verified', d/'profiles'/p.name/'verified')
            shutil.copytree(d/'profiles', r/'profiles', dirs_exist_ok=True)
    for r in (d, d/'fresh/run'):
        for p in (r/'routes').iterdir():
            if not p.is_dir():
                continue
            for name in ['graph.json', 'core.sv', 'ports.svh', 'live.sv']:
                shutil.copyfile(r/'profiles'/p.name[-4:]/name, p/name)
            shutil.copyfile('hardware/g01/route.tcl', p/'route.tcl')

def captures(root, drivers, expected):
    jobs = sorted((root/'main').glob('*/jobs'))
    assert len(jobs) == expected
    for job in jobs:
        idx = job.parent/'index.csv'
        previous = idx.read_bytes()
        subprocess.run([sys.executable, drivers/'validate.py', job.parent], check=True, timeout=600)
        assert idx.read_bytes() == previous, idx
    print(expected, 'simulation transcripts and SAIF indices regenerated', flush=True)

def tables(root, folder, keys):
    out = root/'tables'
    if folder == out:
        folder = root/'expected'
        shutil.copytree(out, folder)
    paced = root.name == 'pace'
    pin_audit.scan(root, keys, ('net',) if paced else ('net', 'timed'))
    switching.audit_bus(root, keys)
    names = ['pins', 'bus', 'windows', 'pairs', 'coverage']
    if paced:
        pace.assess(root.parent)
        names.append('pace')
    else:
        physical.scan(root, out)
        energy.collect(root, out, keys)
        names.extend(['routes', 'paths'])
        if (folder/'placement.csv.gz').exists():
            annotation.count(root)
            names.append('annotation')
            with gzip.open(folder/'placement.csv.gz', 'rb') as f:
                assert (out/'placement.csv').read_bytes() == f.read()
        else:
            names.append('placement')
    for name in names:
        equal(out/(name+'.csv'), folder/(name+'.csv'))

def verify(folder, cache):
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled')
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp).resolve()
        assert shutil.disk_usage(d).free > 13 * 1024**3
        restore(d, folder, cache)
        f, q = d/'fresh/run', d/'pace'
        for r, count in [(d,40), (f,16), (q,8)]:
            captures(r, d/'known', count)
        subprocess.run(['sha256sum', '--quiet', '-c', folder/'external.sha256'], cwd=d, check=True)
        tables(d, folder, KEYS)
        tables(f, f/'tables', pace.KEYS)
        tables(q, q/'tables', pace.KEYS)
        repeat.mapped(d, f, pace.KEYS)
        equal(f/'repeat.csv', folder/'repeat.csv')
        print('PASS 6068 external files, 1396 raw captures and 1620 power rows')

if __name__ == '__main__':
    verify(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
