"""D238 benign write and interruption control. No project imports."""
import os
from pathlib import Path
import sys
from time import sleep


def write_new(path, contents):
    with path.open("xb") as stream:
        stream.write(contents)
        stream.flush()
        os.fsync(stream.fileno())


def publish(staged, final, contents):
    write_new(staged, contents)
    try:
        os.rename(staged, final)
    finally:
        staged.unlink(missing_ok=True)


def main():
    folder, case, delay = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    if case not in {"normal", "interruption"} or folder.name != case:
        raise ValueError("wrong inert case")
    marker = folder / "committed.json"
    initial = b'{"stage":"committed","scientific":false}\n'
    publish(folder / "committed.tmp", marker, initial)
    try:
        publish(folder / "collision.tmp", marker, b'{"unexpected":"overwrite"}\n')
    except FileExistsError:
        if marker.read_bytes() != initial or (folder / "collision.tmp").exists():
            raise RuntimeError("write-exception cleanup failed")
    else:
        raise RuntimeError("no-overwrite rename was not enforced")
    pending = folder / "write.tmp"
    write_new(pending, b'{"stage":"ready_before_rename","scientific":false}\n')
    print("D238 inert staging ready", flush=True)
    try:
        sleep(delay)
        os.rename(pending, folder / "write.json")
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
