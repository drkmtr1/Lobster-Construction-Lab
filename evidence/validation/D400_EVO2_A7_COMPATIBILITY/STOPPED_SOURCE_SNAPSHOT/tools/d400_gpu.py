"""Isolated exact V5 OpenCL scoring with a bounded asynchronous in-order queue.

This adapter neither writes the installation nor imports a campaign coordinator.
Its public scores consume packed permutations on a verified fixed named tree.
"""

from contextlib import ExitStack
import ctypes as ct
from functools import cache
import hashlib
import importlib.util
from pathlib import Path
import time


STOCK_SHA256 = "bd366f00845817b6b7ec6b252e46f09eb07d8d141171c0a3596edff29642bc36"
GIB = 1 << 30
MIB = 1 << 20
MAX_BATCH = 4096
MIN_HOST_AVAILABLE = 8 * GIB
# Bound safety sampling plus one in-flight allocation. The reserve is held
# in addition to the minimum available RAM and the actual device buffers.
HOST_DRAIN_MARGIN = 64 * MIB

SOURCE = b"""
__kernel void defects(__global const uchar *edges, __global const uchar *labels,
                      uint n, __global uchar *result) {
    size_t index = get_global_id(0);
    __global const uchar *row = labels + index*n;
    ulong low = 0;
    ulong high = 0;
    for (uint i=0; i+1<n; ++i) {
        uint d = abs((int)row[edges[2*i]]-(int)row[edges[2*i+1]]);
        if (d < 64)
            low |= ((ulong)1) << d;
        else
            high |= ((ulong)1) << (d-64);
    }
    result[index] = n-1-popcount(low)-popcount(high);
}
"""


class MemoryStatus(ct.Structure):
    _fields_ = [
        ("length", ct.c_uint32),
        ("memory_load", ct.c_uint32),
        ("total_physical", ct.c_uint64),
        ("available_physical", ct.c_uint64),
        ("total_page", ct.c_uint64),
        ("available_page", ct.c_uint64),
        ("total_virtual", ct.c_uint64),
        ("available_virtual", ct.c_uint64),
        ("available_extended_virtual", ct.c_uint64),
    ]


@cache
def _memory_status():
    dll = ct.WinDLL("kernel32", use_last_error=True)
    call = dll.GlobalMemoryStatusEx
    call.argtypes = [ct.POINTER(MemoryStatus)]
    call.restype = ct.c_int
    return call


def host_memory():
    status = MemoryStatus()
    status.length = ct.sizeof(status)
    if not _memory_status()(ct.byref(status)):
        raise ct.WinError(ct.get_last_error())
    return {
        "total_physical_bytes": status.total_physical,
        "available_physical_bytes": status.available_physical,
        "load_percent": status.memory_load,
    }


def stock_module(app):
    path = Path(app).resolve() / "opencl_service.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != STOCK_SHA256:
        raise ValueError("Installed V5 OpenCL source differs from the pinned predecessor")
    spec = importlib.util.spec_from_file_location("d400_exact_v5_opencl", path)
    module = importlib.util.module_from_spec(spec)
    # Execute the checked file directly, so a package cache cannot replace it.
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def _info(device, key, ctype):
    value = ctype()
    status = device.GetDeviceInfo(device.device, key, ct.sizeof(value), ct.byref(value), None)
    if status:
        raise RuntimeError(f"clGetDeviceInfo({key:#x}): OpenCL status {status}")
    return value.value


def device_info(device):
    return {
        **device.identity,
        "global_reported_bytes": _info(device, 0x101F, ct.c_uint64),
        "max_single_allocation_reported_bytes": _info(device, 0x1010, ct.c_uint64),
        "host_unified_memory": bool(_info(device, 0x1035, ct.c_uint32)),
        "compute_units": _info(device, 0x1002, ct.c_uint32),
        "profiling_resolution_ns": _info(device, 0x1025, ct.c_size_t),
    }


def within_buffer_budget(sizes, ceiling, device, host):
    """Count each cl_mem allocation once. Keep host and reported device separate."""
    if type(ceiling) is not int or ceiling <= 0:
        raise ValueError("A positive explicit OpenCL allocation bound must be bound")
    # With one resident ring, every explicit allocation is listed in sizes.
    budget = min(
        ceiling,
        96 * GIB,
        device["global_reported_bytes"] * 4 // 5,
        host["available_physical_bytes"] - MIN_HOST_AVAILABLE - HOST_DRAIN_MARGIN,
    )
    if sum(sizes) > budget or max(sizes) > device["max_single_allocation_reported_bytes"]:
        raise MemoryError("OpenCL allocation exceeds explicit device or host-available bound")
    return budget


def _checked_tree(order, edges):
    if type(order) is not int or not 1 <= order <= 128 or type(edges) is not bytes:
        raise ValueError("Invalid packed V5 tree order or edge type")
    if len(edges) != 2 * (order - 1) or any(v >= order for v in edges):
        raise ValueError("Packed edge bank does not describe the stated vertex inventory")
    parent = list(range(order))

    def root(v):
        while parent[v] != v:
            v = parent[v]
        return v

    for u, v in zip(edges[::2], edges[1::2], strict=True):
        a, b = root(u), root(v)
        if a == b:
            raise ValueError("Packed edge bank contains a loop, duplicate or cycle")
        parent[b] = a


class Scorer:
    """One initialized device, three resident buffers and one in-flight ticket."""

    def __init__(self, app, order, edges, batch, *, buffer_ceiling):
        _checked_tree(order, edges)
        if type(batch) is not int or not 1 <= batch <= MAX_BATCH:
            raise ValueError("Invalid bound for resident score batch")
        self.order, self.edges, self.batch = order, edges, batch
        self.memory_low = host_memory()["available_physical_bytes"]
        if self.memory_low < MIN_HOST_AVAILABLE + HOST_DRAIN_MARGIN:
            raise MemoryError("Insufficient available host memory before device initialization")
        self.pending = None
        self.push_count = self.total_candidates = self.device_ns = 0
        self.sizes = (max(1, len(edges)), batch * order, batch)
        self.life = ExitStack()
        try:
            module = stock_module(app)
            module.SOURCE = SOURCE
            module.GPU_MAX = 128
            self.device = module.Radeon()
            self.life.callback(self.device.close)
            self.check = module._ok
            self.info = device_info(self.device)
            self.bound = within_buffer_budget(self.sizes, buffer_ceiling, self.info, host_memory())
            self.configure_calls()
            self.edge_buffer = self.allocate(self.sizes[0], 36, edges or b"\0")
            self.label_buffer = self.allocate(self.sizes[1], 4, None)
            self.result_buffer = self.allocate(self.sizes[2], 2, None)
            for i, value in enumerate((self.edge_buffer, self.label_buffer, ct.c_uint(order), self.result_buffer)):
                self.check(self.device.SetKernelArg(self.device.kernel, i, ct.sizeof(value), ct.byref(value)))
        except BaseException:
            self.life.close()
            raise

    def configure_calls(self):
        p, u, s = ct.c_void_p, ct.c_uint, ct.c_size_t
        pp = ct.POINTER(p)
        for name, args in (
            ("clEnqueueWriteBuffer", [p, p, u, s, s, p, u, pp, pp]),
            ("clFlush", [p]),
            ("clWaitForEvents", [u, pp]),
            ("clFinish", [p]),
        ):
            fun = getattr(self.device.lib, name)
            fun.restype, fun.argtypes = ct.c_int, args
            setattr(self, name, fun)

    def allocate(self, size, flags, host):
        err = ct.c_int()
        ptr = self.device.CreateBuffer(self.device.context, flags, size, host, ct.byref(err))
        self.check(err.value)
        if not ptr:
            raise RuntimeError("OpenCL reported success without an allocated buffer")
        self.life.callback(self.device.ReleaseMemObject, ptr)
        return ct.c_void_p(ptr)

    def submit(self, rows, count):
        # The raw internal interface is for verified encoders only. Its range
        # check also keeps every possible difference within the two ulong words.
        if self.pending is not None or not self.device.queue:
            raise RuntimeError("A score dispatch needs one idle live queue")
        if type(count) is not int or not 1 <= count <= self.batch or type(rows) is not bytes:
            raise ValueError("Outside the bounded dispatch envelope")
        if len(rows) != count * self.order or max(rows) >= self.order:
            raise ValueError("Packed rank outside the actual graph alphabet")
        available = host_memory()["available_physical_bytes"]
        self.memory_low = min(self.memory_low, available)
        if available < MIN_HOST_AVAILABLE + HOST_DRAIN_MARGIN:
            raise MemoryError("Host-available floor plus drain margin denies dispatch")
        q = self.device.queue
        write, kernel, read = (ct.c_void_p() for _ in range(3))
        scores = (ct.c_ubyte * count)()
        start = time.perf_counter_ns()
        self.pending = (rows, scores, (write, kernel, read), count, start)
        try:
            self.check(self.clEnqueueWriteBuffer(q, self.label_buffer, 0, 0, len(rows),
                                                 rows, 0, None, ct.byref(write)))
            extent = ct.c_size_t(count)
            self.check(self.device.EnqueueNDRangeKernel(q, self.device.kernel, 1, None,
                                                         ct.byref(extent), None, 0, None, ct.byref(kernel)))
            self.check(self.device.EnqueueReadBuffer(q, self.result_buffer, 0, 0, count,
                                                      scores, 0, None, ct.byref(read)))
            self.check(self.clFlush(q))
        except BaseException:
            # A partially enqueued ticket keeps its host buffers until drain.
            self.drain()
            raise
        self.push_count += 1
        self.total_candidates += count

    def _profile(self, event):
        values = []
        for key in (0x1280, 0x1281, 0x1282, 0x1283):
            val = ct.c_ulonglong()
            self.check(self.device.GetEventProfilingInfo(event, key, ct.sizeof(val), ct.byref(val), None))
            values.append(val.value)
        if values != sorted(values):
            raise RuntimeError("OpenCL profiling clock order is inconsistent")
        return values

    def _release_ticket(self, events):
        for event in events:
            if event:
                self.device.ReleaseEvent(event)
        self.pending = None

    def receive(self):
        if self.pending is None:
            raise RuntimeError("No score result pending")
        _, scores, events, count, start = self.pending
        try:
            self.check(self.clWaitForEvents(1, ct.byref(events[2])))
        except BaseException:
            self.drain()
            raise
        try:
            write, run, read = [self._profile(e) for e in events]
            kernel_ns = run[3] - run[2]
            self.device_ns += kernel_ns
            return bytes(scores), {
                "candidates": count,
                "write_ns": write[3] - write[2],
                "kernel_ns": kernel_ns,
                "read_ns": read[3] - read[2],
                "kernel_enqueue_to_start_ns": run[2] - run[0],
                "device_span_ns": read[3] - write[0],
                "host_submit_to_receive_ns": time.perf_counter_ns() - start,
            }
        finally:
            if self.pending is not None:
                self._release_ticket(events)

    def score_candidates(self, graph, candidates, *, pinner):
        """Checked named-bijection entry point for an already bound graph."""
        order, edges, rows, count = pinner(graph, candidates)
        if (order, edges) != (self.order, self.edges):
            raise ValueError("Physical graph differs from the independently bound device tree")
        self.submit(rows, count)
        scores, timings = self.receive()
        return list(scores), {"backend": "OpenCL", **timings}

    def drain(self):
        if self.pending is not None:
            # Native containment guards a device/driver that fails to drain.
            self.check(self.clFinish(self.device.queue))
            self._release_ticket(self.pending[2])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.drain()
        self.life.close()
