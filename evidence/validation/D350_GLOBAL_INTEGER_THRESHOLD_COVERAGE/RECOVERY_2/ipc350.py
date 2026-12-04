"""Bounded read of a committed local Windows job signal."""
from errno import EACCES
import time

from fiber import read, require


def await_identity(path, expected, deadline, *, ended=None, reader=read):
    while time.monotonic() < deadline:
        try:
            actual = reader(path)
        except FileNotFoundError:
            pass
        except PermissionError as error:
            native = getattr(error, "winerror", None)
            if error.errno != EACCES or native not in (None, 32, 33):
                raise
        else:
            require(actual == expected, "IPC_IDENTITY_MISMATCH " + path.name)
            return
        if ended is not None and ended():
            break
        time.sleep(min(.01, max(0, deadline - time.monotonic())))
    raise ValueError("IPC_SIGNAL_UNAVAILABLE " + path.name)


def sharing_control(out, meter):
    """Reproduce the old read failure using actual Win32 share denial."""
    import ctypes
    from ctypes import wintypes
    from fiber import signal

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                  ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    expected = read(out / "go.json")
    observed = []
    for name in ("ready-control.json", "go-control.json"):
        path = out / name
        signal(path, expected)
        handle = kernel.CreateFileW(str(path), 0x80000000, 0, None, 3, 0x80, None)
        require(handle not in (None, ctypes.c_void_p(-1).value), "CONTROL_EXCLUSIVE_OPEN_FAILED")
        try:
            try:
                read(path)
            except PermissionError as error:
                require(error.errno == EACCES, "UNEXPECTED_CONTROL_ERROR")
                old = {"exception": type(error).__name__, "errno": error.errno,
                       "winerror": getattr(error, "winerror", None)}
            else:
                raise ValueError("OLD_READ_DID_NOT_REPRODUCE")
            try:
                await_identity(path, expected, time.monotonic() + .06)
            except ValueError as error:
                require(str(error) == "IPC_SIGNAL_UNAVAILABLE " + name, "PERSISTENT_CONTROL_ERROR")
            else:
                raise ValueError("PERSISTENT_LOCK_ACCEPTED")
            attempts = []

            def release_after_denial(operand):
                nonlocal handle
                attempts.append(operand.name)
                try:
                    return read(operand)
                except PermissionError:
                    require(bool(kernel.CloseHandle(handle)), "FAILED_LOCK_RELEASE")
                    handle = None
                    raise

            await_identity(path, expected, time.monotonic() + 1, reader=release_after_denial)
            require(attempts == [name, name], "RECOVERY_PATH_NOT_EXERCISED")
        finally:
            if handle is not None:
                require(bool(kernel.CloseHandle(handle)), "FAILED_CONTROL_CLEANUP")
        try:
            await_identity(path, {}, time.monotonic() + 1)
        except ValueError as error:
            require(str(error) == "IPC_IDENTITY_MISMATCH " + name, "MISMATCH_CONTROL_ERROR")
        else:
            raise ValueError("MISMATCHED_SIGNAL_ACCEPTED")
        observed.append({"signal": name, "old_read": old, "persistent": "BOUNDED_FAILURE",
                         "valid_after_release": True, "mismatch_rejected": True})
    meter.tick("events", 20_000)
    meter.emit({"kind": "sharing_regression", "outcomes": observed})
    return {"status": "PASS"}
