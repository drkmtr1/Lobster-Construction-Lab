"""Load a bound worker only after both native Jobs release this process."""

import sys

if sys.stdin.buffer.readline() != b'contained\n':
    raise SystemExit(13)

from hashlib import sha256
from pathlib import Path


expected,worker,*arguments=sys.argv[1:]
source=Path(worker).read_bytes()
if sha256(source).hexdigest()!=expected:
    raise SystemExit('Bound worker changed at native handoff')
sys.argv=[worker,*arguments]
scope=dict(__name__='__main__',__file__=worker,__package__=None,__cached__=None,__spec__=None)
exec(compile(source,worker,'exec'),scope)
