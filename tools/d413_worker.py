"""D413 limit and identity wrapper for the unchanged reviewed D412 fiber."""
from pathlib import Path
import sys

if __name__=='__main__' and sys.stdin.buffer.readline()!=b'contained\n':
    raise RuntimeError('Both native Job assignments required')

sys.path.insert(0,str(Path(__file__).resolve().parent))
from d403_signed import require
from d409_worker import verified
from d413_freeze import PURPOSE
import d412_worker

LIMITS=dict(frames=100_000,states=10_000_000,transitions=1_000_000_000,
            differences=500_000_000,checks=16)


def run(row,index,out,identity,fixture):
    require(row.get('duplicate_of') is None and not row['attempts'][index].get('reuse'),
            'Duplicate role or exact retained D412 fiber must not execute')
    d412_worker.LIMITS=LIMITS
    d412_worker.run(row,index,out,identity,fixture)


if __name__=='__main__':
    raw,identity,output,role,index,fixture=sys.argv[1:]
    f,out=Path(raw),Path(output)
    require(f.is_absolute() and out.is_absolute() and out==Path.cwd(),'Absolute immutable paths required')
    data=verified(f,identity)
    require(data['purpose']==(PURPOSE if fixture=='science' else 'D413 disposable fixture'),'Release scope differs')
    run(data['roles'][int(role)],int(index),out,identity,fixture)
