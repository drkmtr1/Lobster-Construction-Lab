"""Fixed, tiny process fixture. It exposes no research execution path."""

import sys

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time


mode=sys.argv[1]
exact=json.loads(Path('INPUT.json').read_bytes())
payload=b'disposable worker output\n'

if mode=='wait':
    Path('ready').touch(exist_ok=False)
    for _ in range(100):
        if Path('pause').exists():
            raise SystemExit(14)
        time.sleep(0.03)
elif mode=='writer':
    with Path('RESULT.json').open('xb') as stream:
        for _ in range(24):
            if Path('pause').exists():
                raise SystemExit(14)
            stream.write(bytes(64*1024))
            stream.flush()
            time.sleep(0.03)
elif mode=='compute':
    # A bounded time-loop inside the harder Windows Job ceiling.
    end=time.process_time()+2
    while time.process_time()<end:
        if Path('pause').exists():
            raise SystemExit(14)
        sha256(b'x'*16000).digest()
elif mode=='child':
    subprocess.Popen([sys.executable,'-I','-B','-c','import time; time.sleep(4)'])
elif mode=='extra':
    Path('UNDECLARED.json').write_text('unexpected artifact')
elif mode=='vanish':
    Path('RESULT.json').write_bytes(payload)
    Path('RESULT.json').unlink()
elif mode=='memory':
    try:
        bytearray(192*1024**2)
    except MemoryError:
        payload=b'memory denied by Windows Job\n'
    else:
        raise SystemExit(15)
elif mode=='valid':
    time.sleep(0.15)
elif mode!='wrong':
    raise SystemExit(16)

if mode!='vanish':
    with Path('RESULT.json').open('xb') as stream:
        stream.write(payload)
with Path('FINAL.json').open('x',encoding='utf-8') as out:
    json.dump(dict(attempt_identity=exact['attempt_identity'] if mode!='wrong' else '0'*64,
        role=exact['role'],charges={'work':1},status='SEALED',
        files={'RESULT.json':{'bytes':len(payload),'sha256':sha256(payload).hexdigest()}}),out)
