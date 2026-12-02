"""Metered publication of a closed, immutable, same-directory admission receipt."""
from os import name as os_name


def publish(destination, record, meter):
    pending = destination.with_name(destination.name + ".pending")
    meter.write(pending, record)
    meter.charge(2)
    if os_name!="nt":
        raise ValueError("Windows nonreplacing admission rename required")
    # A same-directory Windows rename is atomic and refuses an existing target.
    # The protected reader sees only the complete, closed file.
    pending.rename(destination)


def legacy_race(folder, meter):
    """Deterministically interleave the old exclusive open and the real Meter read."""
    path = folder/"legacy-admission.json"
    with path.open("xb") as writer:
        class Interleave:
            def stat(self):
                before = path.stat()
                writer.write(b'{"value":17}\n')
                writer.flush()
                meter.output += len(b'{"value":17}\n')
                meter.charge(2)
                return before

            def read_bytes(self):
                return path.read_bytes()

            def __str__(self):
                return str(path)

        try:
            meter.read(Interleave())
        except ValueError as exc:
            if "unstable input" in str(exc):
                return str(exc)
            raise
    raise ValueError("failed to reproduce direct-publication race")


def controls(folder, meter):
    folder.mkdir()
    raw = legacy_race(folder,meter)
    final = folder/"admission.json"

    class ObservedWrite:
        def write(self, stage, record):
            if final.exists():
                meter.write(stage,record)
                return
            meter.write(stage,record)
            if final.exists() or not stage.exists():
                raise ValueError("private stage was not private")

        def charge(self, n):
            meter.charge(n)

    observed = ObservedWrite()
    publish(final,{"value":17},observed)
    if meter.read(final)[0]!={"value":17}:
        raise ValueError("closed admission readback")
    try:
        publish(final,{"value":19},observed)
    except FileExistsError:
        if meter.read(final)[0]!={"value":17}:
            raise ValueError("admission replacement occurred")
    else:
        raise ValueError("admission replacement accepted")
    return raw
