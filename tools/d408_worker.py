"""Disjoint D408 role/lane jobs with exact conservative operation precharges."""
from collections import Counter, deque
import hashlib
import json
from math import comb, factorial
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))

from d403_signed import require, wire
from d408_select import Frame, Limit, certificate, compile_mode, geometry_stream, historical_filter

LIMITS = dict(frames=1_000_000, states=10_000_000, transitions=200_000_000,
              differences=200_000_000, checks=256)
WINDOW = 16
BLOCK = 32
JOURNAL_BYTES = 24 * 2**20


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, identity):
    data = path.read_bytes()
    require(sha(data) == identity, 'Altered frozen roster')
    return json.loads(data)


class Meter:
    def __init__(self, out, limits):
        self.out = out
        self.limits = limits
        self.total = Counter()
        self.until_guard = 0
        self.cpu = time.process_time()
        self.start = time.monotonic()

    def elapsed(self):
        return {'cpu':time.process_time()-self.cpu,'wall':time.monotonic()-self.start}

    def guard(self):
        span = self.elapsed()
        if (self.out.parent / 'pause').exists():
            raise Limit('orderly-pause')
        if span['cpu'] >= 2320:
            raise Limit('role-CPU-guard')
        if span['wall'] >= 3490:
            raise Limit('role-wall-guard')

    def charge(self, **counts):
        self.until_guard -= 1
        if self.until_guard <= 0 or 'checks' in counts:
            self.guard()
            self.until_guard = 128
        for name, increment in counts.items():
            if self.total[name] + increment > self.limits[name]:
                raise Limit('precharge-' + name)
        self.total.update(counts)


def run_role(role, lane, out, bound, test):
    require(lane in ('G','D'), 'Unregistered D408 lane')
    limits = LIMITS | ({'states':0} if test == 'cap' else {})
    meter = Meter(out,limits)
    notes = Counter()
    adverse = {}
    done = 0
    entered = 0
    written = 0
    checkpoint = 0
    witness = None
    reason = None
    queue = deque()
    current = None
    out.mkdir()
    n,k = len(role['target']['vertices']),role['k']
    expected_geometries = comb(n,k)*factorial(k)*len(role['modes'])
    require(expected_geometries == role['geometry_cells'], 'Frozen geometry count drift')

    def note(kind, scope, detail=None):
        notes[kind] += 1
        samples = adverse.setdefault(kind,[])
        if len(samples) < 3:
            samples.append(dict(cursor=json.loads(wire(scope)),detail=detail))

    journal = hashlib.sha256()
    with (out/'JOURNAL.jsonl').open('xb',buffering=0) as stream:
        def emit(kind, **record):
            nonlocal written
            encoded = wire(dict(kind=kind,**record))
            if kind not in ('seal','positive') and written + len(encoded) > JOURNAL_BYTES - 65536:
                raise Limit('role-journal-guard')
            require(written + len(encoded) <= JOURNAL_BYTES, 'Journal closeout exceeded reservation')
            stream.write(encoded)
            journal.update(encoded)
            written += len(encoded)

        def frontier():
            active = [f.scope for f,_ in queue]
            if current is not None:
                active.insert(0,current.scope)
            return active

        try:
            emit('header',role=role['id'],lane=lane,freeze=bound,geometries=expected_geometries)
            meter.guard()
            meter.charge(transitions=n*n*len(role['modes'])*8)
            compiled = [compile_mode(role,mode) for mode in role['modes']]
            exclude = historical_filter(role,meter.charge) if lane == 'G' else lambda _: None
            menu = geometry_stream(role,meter.charge)
            more = True
            while more or queue:
                while more and len(queue) < WINDOW:
                    geometry = next(menu,None)
                    if geometry is None:
                        more = False
                    else:
                        f = Frame(compiled[geometry[1]],geometry,lane,meter.charge,exclude,note)
                        emit('entered',geometry=geometry)
                        entered += 1
                        queue.append((f,f.solve()))
                if not queue:
                    break
                current, traversal = queue.popleft()
                # Disposable forced-interruption path is isolated from scientific mode.
                if test == 'force':
                    emit('checkpoint',unvisited=expected_geometries-entered,frontier=frontier(),
                         charged=dict(meter.total))
                    (out/'force_ready').write_bytes(b'disposable exact frontier\n')
                    while True:
                        time.sleep(.02)
                        meter.guard()
                for _ in range(BLOCK):
                    try:
                        ranks = next(traversal)
                    except StopIteration:
                        emit('geometry-seal',cursor=current.scope)
                        done += 1
                        current = None
                        break
                    if ranks is not None:
                        checked = certificate(role,current.geometry,ranks,lane,meter.charge)
                        emit('positive',certificate=checked)
                        witness = checked
                        break
                if witness:
                    break
                if current is not None:
                    queue.append((current,traversal))
                    current = None
                if meter.total['states'] >= checkpoint:
                    emit('checkpoint',unvisited=expected_geometries-entered,frontier=frontier(),
                         charged=dict(meter.total))
                    checkpoint = meter.total['states'] + 8192
            require(witness or done == entered == expected_geometries,'Unexpected early geometry close')
        except Limit as exc:
            reason = str(exc)
        status = 'positive' if witness else ('INCOMPLETE' if reason else 'complete-restricted')
        close = dict(status=status,reason=reason,entered_geometries=entered,complete_geometries=done,
                     unvisited_geometries=expected_geometries-entered,frontier=frontier(),
                     charged=dict(meter.total))
        emit('seal',**close)
    result = dict(id=role['id'],lane=lane,freeze=bound,**close,witness=witness,
                  notes=dict(notes),adverse=adverse,elapsed=meter.elapsed(),
                  journal_sha256=journal.hexdigest(),journal_bytes=written)
    with (out/'RECEIPT.json').open('xb') as stream:
        stream.write(wire(result))


def dispatch(path, digest, out, purpose, capacity):
    frozen = verified(path,digest)
    expected = 'D408 retained named physical roles' if purpose == 'science' else 'D408 disposable controls'
    require(frozen['purpose'] == expected, 'Wrong scientific or disposable roster boundary')
    jobs = [(i,lane) for i in range(len(frozen['roles'])) for lane in 'GD']
    require(len(jobs) <= capacity, 'Insufficient native independent job slots')
    ps = []
    for i,lane in jobs:
        p = subprocess.Popen([sys.executable,'-I','-B',str(Path(__file__).resolve()),'worker',
                              str(path),digest,str(out),purpose,str(i),lane],cwd=out)
        ps.append((i,lane,p))
    results = [(i,lane,p.wait()) for i,lane,p in ps]
    (out/'DISPATCH.json').write_bytes(wire(dict(children=results,launches=len(results))))
    require(all(code == 0 for i,lane,code in results), 'Worker failed before normal seal')


def main():
    which, filename, digest, output, purpose, *args = sys.argv[1:]
    path, out = Path(filename).resolve(),Path(output).resolve()
    if which == 'worker':
        i,lane=args
        frozen = verified(path,digest)
        require((frozen['purpose'] == 'D408 retained named physical roles') == (purpose == 'science'),
                'Fixture and science identities cannot be substituted')
        run_role(frozen['roles'][int(i)],lane,out/f'{int(i):02d}-{lane}',digest,purpose)
    elif which == 'dispatch':
        require(sys.stdin.buffer.readline() == b'contained\n', 'Native Job release token absent')
        dispatch(path,digest,out,purpose,int(args[0]))
    else:
        raise ValueError('Unregistered worker mode')


if __name__ == '__main__':
    main()
