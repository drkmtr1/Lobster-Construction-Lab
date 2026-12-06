"""Independent retained-only D379 audit for issued initial comparison.

Only document verification is performed. No producer geometry or counting
code is imported, and no unretained rank, cut, or allocation is evaluated.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
D = ROOT / "evidence" / "validation" / "D379_SYMMETRIC_COMPRESSION_ORDINARY_BYPASS"
SUPPORT = D.with_name("D366_BALANCED_ENTRY_COORDINATED_REPAIR")
sys.path[:0] = [str(ROOT), str(SUPPORT)]
from lcl.verify import verify_certificate, verify_graph
from support366 import Native

EXPECTED = json.loads("{\"A-L2\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:p0:0\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":1,\"b1\":1,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"m\":9,\"topology_sha256\":\"38ba492470dd87becadd4bc2a0bb00941c075c6e4a62e5ac6a5616acd8b1c4f4\",\"topology_bytes\":215},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p1:1\",\"p1\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:p0:0\",\"l:p1:0\",\"l:p1:1\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"quotas\":{\"p0\":1,\"p1\":2,\"p2\":0,\"p3\":1,\"b1\":1,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\",\"l:p1:1\"],\"p2\":[],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"m\":11,\"topology_sha256\":\"e488f82c89cdca79d75d2fe094e4bf22d0a6b7aaa036cbdb6dc5980e0c80a5b0\",\"topology_bytes\":265},\"receiver\":\"p1\",\"L\":2},\"A-L5\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:p0:0\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":1,\"b1\":1,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"m\":9,\"topology_sha256\":\"38ba492470dd87becadd4bc2a0bb00941c075c6e4a62e5ac6a5616acd8b1c4f4\",\"topology_bytes\":215},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p2\"],[\"l:p0:0\",\"p0\"],[\"l:p1:0\",\"p1\"],[\"l:p1:1\",\"p1\"],[\"l:p1:2\",\"p1\"],[\"l:p1:3\",\"p1\"],[\"l:p1:4\",\"p1\"],[\"l:p3:0\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b2:0\",\"l:p0:0\",\"l:p1:0\",\"l:p1:1\",\"l:p1:2\",\"l:p1:3\",\"l:p1:4\",\"l:p3:0\",\"p0\",\"p1\",\"p2\",\"p3\"]},\"quotas\":{\"p0\":1,\"p1\":5,\"p2\":0,\"p3\":1,\"b1\":1,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[\"l:p1:0\",\"l:p1:1\",\"l:p1:2\",\"l:p1:3\",\"l:p1:4\"],\"p2\":[],\"p3\":[\"l:p3:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"]],\"m\":14,\"topology_sha256\":\"23405fb34d7f10cfa04eeb08a50e7ca7c950eaf236373af3ade8b8633274496f\",\"topology_bytes\":340},\"receiver\":\"p1\",\"L\":5},\"B-L2\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":0,\"p4\":1,\"b1\":2,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"b3\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"m\":14,\"topology_sha256\":\"6b3c1cedb263a825d1a7408bf03bc90a37b54cc98d2e3298d00e2904ed5bd1ac\",\"topology_bytes\":324},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p2:1\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p2:1\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":2,\"p3\":0,\"p4\":1,\"b1\":2,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\",\"l:p2:1\"],\"p3\":[],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"b3\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"m\":16,\"topology_sha256\":\"2e903ea415cba42eaee6a0ebf5405a7bfc3089a41634f449243f34a1e03d3b49\",\"topology_bytes\":374},\"receiver\":\"p2\",\"L\":2},\"B-L5\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":0,\"p4\":1,\"b1\":2,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"b3\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"m\":14,\"topology_sha256\":\"6b3c1cedb263a825d1a7408bf03bc90a37b54cc98d2e3298d00e2904ed5bd1ac\",\"topology_bytes\":324},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p2\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p3\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"l:p2:1\",\"p2\"],[\"l:p2:2\",\"p2\"],[\"l:p2:3\",\"p2\"],[\"l:p2:4\",\"p2\"],[\"l:p4:0\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"l:p2:1\",\"l:p2:2\",\"l:p2:3\",\"l:p2:4\",\"l:p4:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":5,\"p3\":0,\"p4\":1,\"b1\":2,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\",\"l:p2:1\",\"l:p2:2\",\"l:p2:3\",\"l:p2:4\"],\"p3\":[],\"p4\":[\"l:p4:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p2\"],[\"b3\",\"p3\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"]],\"m\":19,\"topology_sha256\":\"6be7b113b6a00c9b74aeafba9954e622d33505cf1fc9df9ab86cccb3c568340d\",\"topology_bytes\":449},\"receiver\":\"p2\",\"L\":5},\"C-L2\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"p0\",\"p1\",\"p2\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":1,\"b1\":1,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"m\":11,\"topology_sha256\":\"6a0b4abcf11ce293049ac02d2888c3dd286936826bdc154e383f1fde24e5ba64\",\"topology_bytes\":265},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"l:b2:2\"],[\"b2\",\"l:b2:3\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b2:1\",\"l:b2:2\",\"l:b2:3\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"p0\",\"p1\",\"p2\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":1,\"b1\":1,\"b2\":4,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\",\"l:b2:1\",\"l:b2:2\",\"l:b2:3\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"m\":13,\"topology_sha256\":\"82d502cd61a7b0fca7883790510bf52b55c554bb97c9ed634809274514afed06\",\"topology_bytes\":315},\"receiver\":\"b2\",\"L\":2},\"C-L5\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b2:1\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"p0\",\"p1\",\"p2\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":1,\"b1\":1,\"b2\":2,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\",\"l:b2:1\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"m\":11,\"topology_sha256\":\"6a0b4abcf11ce293049ac02d2888c3dd286936826bdc154e383f1fde24e5ba64\",\"topology_bytes\":265},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"l:b2:1\"],[\"b2\",\"l:b2:2\"],[\"b2\",\"l:b2:3\"],[\"b2\",\"l:b2:4\"],[\"b2\",\"l:b2:5\"],[\"b2\",\"l:b2:6\"],[\"b2\",\"p1\"],[\"b3\",\"l:b3:0\"],[\"b3\",\"p1\"],[\"l:p0:0\",\"p0\"],[\"l:p2:0\",\"p2\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"spine\":[\"p0\",\"p1\",\"p2\"],\"vertices\":[\"b1\",\"b2\",\"b3\",\"l:b1:0\",\"l:b2:0\",\"l:b2:1\",\"l:b2:2\",\"l:b2:3\",\"l:b2:4\",\"l:b2:5\",\"l:b2:6\",\"l:b3:0\",\"l:p0:0\",\"l:p2:0\",\"p0\",\"p1\",\"p2\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":1,\"b1\":1,\"b2\":7,\"b3\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[\"l:p2:0\"],\"b1\":[\"l:b1:0\"],\"b2\":[\"l:b2:0\",\"l:b2:1\",\"l:b2:2\",\"l:b2:3\",\"l:b2:4\",\"l:b2:5\",\"l:b2:6\"],\"b3\":[\"l:b3:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p1\"],[\"b3\",\"p1\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"]],\"m\":16,\"topology_sha256\":\"7dc3725cef79571e9e5e6587d7fc9c1b1fc530f32d020d8cae5f2e3dfae2e575\",\"topology_bytes\":390},\"receiver\":\"b2\",\"L\":5},\"D-L2\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p4\"],[\"l:p0:0\",\"p0\"],[\"l:p5:0\",\"p5\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:p0:0\",\"l:p5:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":0,\"p4\":0,\"p5\":1,\"b1\":2,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[],\"p4\":[],\"p5\":[\"l:p5:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"m\":12,\"topology_sha256\":\"b3b45551806902324a470e59e3b098da0392bb1d780f047aa56e224a3b88cfe6\",\"topology_bytes\":274},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p4\"],[\"l:p0:0\",\"p0\"],[\"l:p3:0\",\"p3\"],[\"l:p3:1\",\"p3\"],[\"l:p5:0\",\"p5\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:p0:0\",\"l:p3:0\",\"l:p3:1\",\"l:p5:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":2,\"p4\":0,\"p5\":1,\"b1\":2,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[\"l:p3:0\",\"l:p3:1\"],\"p4\":[],\"p5\":[\"l:p5:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"m\":14,\"topology_sha256\":\"a860bb872a61a3e44d205649e88b163dc53268e4e26953dd5e7ecbd2fc01e328\",\"topology_bytes\":324},\"receiver\":\"p3\",\"L\":2},\"D-L5\":{\"base\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p4\"],[\"l:p0:0\",\"p0\"],[\"l:p5:0\",\"p5\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:p0:0\",\"l:p5:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":0,\"p4\":0,\"p5\":1,\"b1\":2,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[],\"p4\":[],\"p5\":[\"l:p5:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"m\":12,\"topology_sha256\":\"b3b45551806902324a470e59e3b098da0392bb1d780f047aa56e224a3b88cfe6\",\"topology_bytes\":274},\"target\":{\"graph\":{\"edges\":[[\"b1\",\"l:b1:0\"],[\"b1\",\"l:b1:1\"],[\"b1\",\"p1\"],[\"b2\",\"l:b2:0\"],[\"b2\",\"p4\"],[\"l:p0:0\",\"p0\"],[\"l:p3:0\",\"p3\"],[\"l:p3:1\",\"p3\"],[\"l:p3:2\",\"p3\"],[\"l:p3:3\",\"p3\"],[\"l:p3:4\",\"p3\"],[\"l:p5:0\",\"p5\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"spine\":[\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"],\"vertices\":[\"b1\",\"b2\",\"l:b1:0\",\"l:b1:1\",\"l:b2:0\",\"l:p0:0\",\"l:p3:0\",\"l:p3:1\",\"l:p3:2\",\"l:p3:3\",\"l:p3:4\",\"l:p5:0\",\"p0\",\"p1\",\"p2\",\"p3\",\"p4\",\"p5\"]},\"quotas\":{\"p0\":1,\"p1\":0,\"p2\":0,\"p3\":5,\"p4\":0,\"p5\":1,\"b1\":2,\"b2\":1},\"leaves\":{\"p0\":[\"l:p0:0\"],\"p1\":[],\"p2\":[],\"p3\":[\"l:p3:0\",\"l:p3:1\",\"l:p3:2\",\"l:p3:3\",\"l:p3:4\"],\"p4\":[],\"p5\":[\"l:p5:0\"],\"b1\":[\"l:b1:0\",\"l:b1:1\"],\"b2\":[\"l:b2:0\"]},\"core_edges\":[[\"b1\",\"p1\"],[\"b2\",\"p4\"],[\"p0\",\"p1\"],[\"p1\",\"p2\"],[\"p2\",\"p3\"],[\"p3\",\"p4\"],[\"p4\",\"p5\"]],\"m\":17,\"topology_sha256\":\"31eb267880f1cc871ebb3a7fdc3f80ee774be5e8476c944f18efdd38db95db77\",\"topology_bytes\":399},\"receiver\":\"p3\",\"L\":5}}")

MIB = 1 << 20
GIB = 1 << 30
CAPS = {"frames":300,"prefixes":5_000_000,"options":40_000_000,"raw":16*MIB}
NATIVE = {"cpu":300,"wall":450,"read":128*MIB,"write":128*MIB}

def need(value, reason):
    if not value:
        raise ValueError(reason)

def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode("utf-8") + b"\n"

def files(path, limit=16*MIB):
    n = path.stat().st_size
    need(0 <= n <= limit, ("oversized documentary record",path.name,n))
    raw = path.read_bytes()
    return json.loads(raw),sha256(raw).hexdigest(),n

def verify_registry(roster):
    need(set(roster)==set(EXPECTED),"actual issued roster case identity")
    graphs={}
    for case,expect in EXPECTED.items():
        current=roster[case]
        need(set(current)==set(expect) and current["L"]==expect["L"]
             and current["receiver"]==expect["receiver"],"actual original receiver and width")
        for kind in ("base","target"):
            rec,e=current[kind],expect[kind]
            need({k:v for k,v in rec.items() if k!="digest"}==
                 {k:v for k,v in e.items() if k!="topology_bytes"},("actual independent original",case,kind))
            g=rec["graph"]
            canon=packed({"edges":g["edges"],"vertices":g["vertices"]})
            need(sha256(canon).hexdigest()==e["topology_sha256"] and len(canon)==e["topology_bytes"],
                 "exact independent named graph canonical digest")
            checked=verify_graph(g)
            need(checked["valid"] and checked["graph_digest"]==rec["digest"],("unchanged graph checker",case,kind))
            graphs[(case,kind)]=checked["graph_digest"]
        before={tuple(e) for e in current["base"]["graph"]["edges"]}
        after={tuple(e) for e in current["target"]["graph"]["edges"]}
        U=current["receiver"]
        added=set(current["target"]["leaves"][U])-set(current["base"]["leaves"][U])
        need(before<=after and after-before=={tuple(sorted((U,v))) for v in added}
             and len(added)==current["L"],"actual original only appended named receiver pendants")
    return graphs

def key(h):
    return tuple(sorted(h.items()))

def inventory(original,h,v0):
    fixed=set(original["quotas"])
    if v0 is not None:
        need(v0 in original["graph"]["vertices"] and v0 not in fixed,"actual retained pendant name")
        fixed.add(v0)
    m=original["m"]
    if set(h)!=fixed or len(set(h.values()))!=len(fixed) or any(type(x) is not int or not 0<=x<=m for x in h.values()):
        return {"reject":"labels"}
    edges=[e for e in original["graph"]["edges"] if set(e)<=fixed]
    weights=[abs(h[u]-h[v]) for u,v in edges]
    if not all(weights) or len(set(weights))!=len(weights):
        return {"reject":"duplicate-or-zero-fixed-weight","edges":edges,"weights":weights}
    R=sorted(set(range(m+1)).difference(h.values()))
    Df=sorted(set(range(1,m+1))-set(weights))
    pools={u:[v for v in names if v!=v0] for u,names in original["leaves"].items()}
    need(len(R)==len(Df)==sum(map(len,pools.values())),"retained literal inventory cardinality")
    return {"R":R,"D":Df,"edges":edges,"weights":weights,"leaves":pools}

def descriptor(original,what):
    """Reconstruct one already retained descriptor, never generate a menu."""
    if what==["D378-special"]:
        need(original["topology_sha256"]==EXPECTED["B-L2"]["base"]["topology_sha256"],
             "special operand was not exact issued base")
        return {"p0":5,"p1":3,"p2":12,"p3":1,"p4":14,"b1":7,"b2":2,"b3":13,"l:p4:0":0},"l:p4:0"
    end,retained,shape,gaps=what
    need(type(end) is int and end in (0,1) and type(retained) is bool
         and shape in ("first","last","middle","balanced"),"allowed retained rank descriptor")
    spine=original["graph"]["spine"]
    raw=list(spine if end==0 else spine[::-1])
    v0=original["leaves"][raw[0]][0] if retained else None
    path=[v0,*raw] if v0 is not None else raw
    edges=[*original["core_edges"],*([[v0,raw[0]]] if v0 is not None else [])]
    e=len(edges)
    free=original["m"]-e
    l,r=divmod(free,e)
    index={"first":0,"last":e-1,"middle":(e-1)//2}
    expect=([l+int(j<r) for j in range(e)] if shape=="balanced" else
            [free*int(j==index[shape]) for j in range(e)])
    need(expect==gaps,"exact issued gap template for retained frame")
    g={path[0]:0}
    available=list(range(1,e+1))
    for i,u in enumerate(path):
        off=sorted(v if u==a else a for a,v in edges if u in (a,v)
                   and (v if u==a else a) not in path)
        for v in off+path[i+1:i+2]:
            g[v]=available.pop(-1 if i%2==0 else 0)
    need(not available and set(g)==set(original["quotas"])|({v0} if v0 is not None else set()),
         "independent literal retained D290 rank recipe")
    return {u:j+sum(expect[:j]) for u,j in g.items()},v0

def audit_source_geometry(base,src):
    h,v0=src["h"],src["v0"]
    inv=inventory(base,h,v0)
    need(inv==src["inventory"],"retained source literal resources")
    for line in src["lineage"]:
        need(descriptor(base,line)==(h,v0),"retained source frame from independent D290 descriptor")
    return inv

def guarded(base,h,v0,inv,p,U):
    m=base["m"]
    mirrored=h[U]<p
    values={u:m-x if mirrored else x for u,x in h.items()}
    cut=m+1-p if mirrored else p
    cross=sorted(abs(values[u]-values[v]) for u,v in inv["edges"]
                 if (values[u]<cut)!=(values[v]<cut))
    d=cross[0] if cross else None
    R=[m-x if mirrored else x for x in inv["R"]]
    hosts={u for u,L in inv["leaves"].items() if L}
    reasons=[]
    if v0 is None or values[v0]!=0 or not any(v0 in names and values[u]==m for u,names in base["leaves"].items()):
        reasons.append("designated-max-receipt")
    if not cross or cross!=list(range(d,m+1)):
        reasons.append("crossed-suffix")
    if any(x<cut for x in R) or any(values[u]<cut for u in hosts):
        reasons.append("old-resources-side")
    if d is None or values[U]!=cut+d-1:
        reasons.append("receiver")
    if d is None or any(abs(x-values[u])>=d for x in R for u in hosts|{U}):
        reasons.append("old-target-host-eligibility")
    return {"pass":not reasons,"reasons":reasons,"mirrored":mirrored,"threshold":d,"crossed":cross}

def result_state(result):
    status=result["status"]
    bound=result["lower_bound"]
    need(type(bound) is int and bound>=0 and type(result["job_stop"]) is bool,"literal result lower bound")
    for key,cap in (("prefixes",100000),("options",800000)):
        need(type(result[key]) is int and 0<=result[key]<=cap,"individual per-frame science cap")
    need((result["witness"] is not None)==(bound>0),"retained first physical positive")
    if status=="EXACT":
        need(result["reason"] is None and not result["job_stop"] and type(result["N"]) is int
             and result["N"]==bound and type(result["parity"]) is int and result["parity"]==bound%2,
             "exact integer/parity reconciliation")
        return "zero" if not bound else "odd" if bound%2 else "positive-even"
    need(status=="INCOMPLETE" and result["N"] is None and result["parity"] is None
         and isinstance(result["reason"],str) and result["reason"],"incomplete count keeps unknown parity")
    return "incomplete-positive" if bound else "incomplete-unresolved"

def witness(original,frame,result,expected_digest):
    found=result["witness"]
    if found is None:
        return 0
    h,keep=frame["h"],frame["v0"]
    inv=inventory(original,h,keep)
    need("R" in inv and inv==frame["inventory"],"witness retained frame literal resources")
    labels,pools=found["labels"],found["pools"]
    g=original["graph"]
    need(set(labels)==set(g["vertices"]) and all(type(x) is int for x in labels.values())
         and sorted(labels.values())==list(range(original["m"]+1)),"exact named original-alphabet permutation")
    need(all(labels[u]==x for u,x in h.items()),"witness does not represent its frozen frame")
    weights=[abs(labels[u]-labels[v]) for u,v in g["edges"]]
    need(sorted(weights)==list(range(1,original["m"]+1))
         and verify_certificate(g,labels,expected_digest)["valid"],"unchanged original checker literal positive")
    actual={u:sorted(labels[v] for v in W) for u,W in inv["leaves"].items() if W}
    need(actual==pools,"actual named sibling receipts equal retained physical word")
    need(sorted(x for Z in pools.values() for x in Z)==inv["R"] and
         sorted(abs(x-h[u]) for u,P in pools.items() for x in P)==inv["D"],"both literal free inventories")
    return len(weights)

def motion(old,src,frame,option,w,L,U):
    p=option["cut"]
    need(type(p) is int and 1<=p<=old["m"],"issued cut bound")
    h,v0=src["h"],src["v0"]
    inv=audit_source_geometry(old,src)
    need("R" in inv and frame["h"]=={u:x+(L if x>=p else 0) for u,x in h.items()}
         and frame["v0"]==v0,"retained target actual core stretch and debit name")
    guard=guarded(old,h,v0,inv,p,U)
    need(guard==option["guard"],"exact D378 guard/disposition on retained positive lineage")
    excepts,old_receipts=[],[]
    for u,W in sorted(w["pools"].items()):
        high=h[u]>=p
        s="high" if high else "low"
        for x in W:
            d=abs(x-frame["h"][u])
            if p<=x<p+L:
                if u!=U:
                    excepts.append([x-p,u,s,d])
            else:
                y=x if x<p else x-L
                need(y in inv["R"],"actual old incidence receipt lifted from old unused label")
                old_receipts.append([x,y,u,s,d,abs(y-h[u])])
    m=old["m"]
    clean=[[c,L-1-c] for c in range(m+1,(L-2)//2+1)
           if all(min(abs(r[0]-c),abs(r[0]-(L-1-c)))>m for r in excepts)]
    K=sum(len(P) for u,P in inv["leaves"].items() if u!=U)
    return {"source":src["id"],"cut":p,"exceptional_new":excepts,"old_receipts":old_receipts,
            "clean_delete_pairs":clean,"uniform_admissibility_bound_met":L>=m,
            "periodic_tail_bound_met":L>=8*(m+1)*(K+2)}


def audit_one(case,record,sealed,run,graphs,known):
    root=run/case
    outcome,o_sha,o_len=files(root/"OUTCOME.json")
    memo,m_sha,m_len=files(root/"SOURCE_COUNTS.json")
    seal,s_sha,s_len=files(root/"SEAL.json")
    need(sealed=={"event":"sealed","case":case,"seal":s_sha,"status":outcome["status"]}
         and outcome["case"]==case and seal["outcome"]==o_sha and seal["sources"]==m_sha,
         "actual booked terminal seal and source receipt file")
    need(outcome["status"] in ("COMPLETE","INCOMPLETE") and outcome["digest"]==graphs[case,"target"]
         and outcome["m"]==record["target"]["m"],"registered target and execution terminal")
    base,target,L,U=(record[n] for n in ("base","target","L","receiver"))
    sources,frames={},{}
    source_keys,frame_keys=set(),set()
    walked_targets,walked_sources={},{}
    first_source={}
    fresh={}
    trace_hash,precount=sha256(),sha256()
    t_len=0
    frozen=None
    categories=Counter()
    source_categories=Counter()
    witness_weights=Counter()
    witness_counts=Counter()
    result_charges=Counter()
    checks=Counter()
    off_guard_spectrum=Counter()
    positive_frames=[]
    previous=None
    probes=Counter()
    probe_ids={name:set() for name in ("base","stretch","direct")}
    pending=None
    phase=-1
    with (root/"trace.jsonl").open("rb") as stream:
        for raw in iter(lambda:stream.readline(MIB+1),b""):
            n=len(raw)
            need(n<=MIB and raw.endswith(b"\n"),"exact compact trace framing")
            trace_offset=t_len
            t_len+=n
            need(t_len<=CAPS["raw"],"individual scientific trace cap")
            trace_hash.update(raw)
            row=json.loads(raw)
            t=row["type"]
            if t=="probe":
                lane=row["lane"]
                need(frozen is None and pending is None and lane in probe_ids,"one charged geometry probe per recorded receipt")
                nextphase={"base":0,"stretch":1,"direct":2}[lane]
                need(nextphase>=phase,"ordered actual geometry lanes")
                phase=nextphase
                if lane=="stretch":
                    j,p=row["source"],row["cut"]
                    need(set(row)=={"type","lane","source","cut"} and j in sources
                         and "R" in sources[j]["inventory"] and type(p) is int and 1<=p<=base["m"],
                         "actual recorded stretched proposal identity")
                    sig=(j,p)
                else:
                    what=row["descriptor"]
                    need(set(row)=={"type","lane","h","descriptor"},"literal independent rank proposal identity")
                    if what==["D378-special"]:
                        need(case.startswith("B-") and lane=="base","issued retained independent special frame")
                        sig=("special",)
                    else:
                        end,retained,shape,gaps=what
                        need(type(end) is int and end in (0,1) and type(retained) is bool
                             and shape in ("first","last","middle","balanced"),"legal retained descriptor kind")
                        sig=(end,retained,shape)
                need(sig not in probe_ids[lane],"repeated charged descriptor in retained stream")
                probe_ids[lane].add(sig)
                probes[lane]+=1
                pending=row
                precount.update(raw)
            elif t in ("base","frame","base-lineage","frame-lineage"):
                need(frozen is None and pending is not None and previous=="probe","frame receipt outside its geometry probe")
                is_base=t.startswith("base")
                lane=pending["lane"]
                need(is_base==(lane=="base"),"actual geometry phase")
                items,keys=(sources,source_keys) if is_base else (frames,frame_keys)
                if t.endswith("-lineage"):
                    need(set(row)=={"type","id","lineage"} and row["id"] in items and row["lineage"] not in items[row["id"]]["lineage"],
                         "actual duplicate has a unique earlier partial-map receipt")
                    frame=items[row["id"]]
                    line=row["lineage"]
                    frame["lineage"].append(line)
                else:
                    k=key(row["h"])
                    need(type(row["id"]) is int and row["id"]==len(items) and k not in keys and len(row["lineage"])==1,
                         "unique actual partial labeling and contiguous recorded ordinal")
                    need("reject" in row["inventory"] or {"R","D","edges","weights","leaves"}==set(row["inventory"]),
                         "recorded inventory schema")
                    keys.add(k)
                    items[row["id"]]=row
                    frame=row
                    line=row["lineage"][0]
                if lane=="base":
                    need(line==pending["descriptor"] and pending["h"]==frame["h"],"base descriptor and actual receipt")
                elif lane=="direct":
                    need(line=={"lane":"direct","descriptor":pending["descriptor"]} and pending["h"]==frame["h"],
                         "direct target descriptor and actual receipt")
                else:
                    need(set(line)=={"lane","source","cut","guard"} and line["lane"]=="stretch"
                         and (line["source"],line["cut"])==(pending["source"],pending["cut"]),
                         "stretched target actual proposal lineage receipt")
                pending=None
                precount.update(raw)
            elif t=="menu-frozen":
                need(frozen is None and pending is None and previous in ("frame","frame-lineage")
                     and row["geometry_sha256"]==precount.hexdigest()==outcome["menu"]
                     and row["frames"]==len(frames) and row["bases"]==len(sources),"exact geometry menu freeze occurred before counts")
                need(probes["base"]==16+int(case.startswith("B-")) and probes["direct"]==16
                     and probes["stretch"]==base["m"]*sum("R" in v["inventory"] for v in sources.values()),
                     "entire recorded declared probe menu from combinatorial scope and unique retained IDs")
                frozen=row
            elif t=="target-count":
                need(frozen is not None and previous in ("target-count","source-count","menu-frozen"),"target count ordering")
                j=row["frame"]
                frame=frames[j]
                need(j>max(walked_targets,default=-1) and "R" in frame["inventory"],"counted an out-of-order or ineligible target")
                walked_targets[j]=row
                v=row["result"]
                kind=result_state(v)
                categories[kind]+=1
                for counter in ("prefixes","options"):
                    result_charges[counter]+=v[counter]
                w=witness(target,frame,v,graphs[case,"target"])
                if not w:
                    need(row["migrations"]==[],"migration provided without a named positive")
                    previous=t
                    continue
                flags=set()
                move=[]
                for line in frame["lineage"]:
                    if line["lane"]=="direct":
                        need(descriptor(target,line["descriptor"])==(frame["h"],frame["v0"]),
                             "retained positive belongs to its true independent direct geometry")
                        flags.add("direct")
                    else:
                        s=line["source"]
                        first_source.setdefault(s,j)
                        receipt=motion(base,sources[s],frame,line,v["witness"],L,U)
                        move.append(receipt)
                        flags.add("guarded-stretch" if line["guard"]["pass"] else "outside-stretch")
                        if not line["guard"]["pass"]:
                            for reason in line["guard"]["reasons"]:
                                off_guard_spectrum[reason]+=1
                need(move==row["migrations"],"actual migration, exceptional side, boundary and threshold receipts")
                witness_counts["target"]+=1
                witness_weights["target"]+=w
                checks.update(flags)
                if "outside-stretch" in flags and "guarded-stretch" not in flags:
                    checks["outside-stretch-no-guarded-lineage"]+=1
                positive_frames.append({"frame":j,"trace_offset":trace_offset,"kind":kind,"lanes":sorted(flags),
                      "literal_certificate_sha256":sha256(packed(v["witness"]["labels"])).hexdigest(),
                      "stretch_sources":sorted({path["source"] for path in move})})
            elif t=="source-count":
                need(frozen is not None and previous in ("target-count","source-count"),"source count without target positive")
                j=row["source"]
                s=sources[j]
                start=row["first_positive_frame"]
                need(j not in walked_sources and first_source.get(j)==start and start==max(walked_targets),
                     "memoized source count requested by first actual witnessed target lineage")
                walked_sources[j]=row
                receipt_key=sha256(packed([graphs[case,"base"],s["h"]])).hexdigest()
                need(receipt_key==row["receipt_key"],"actual source memo key includes original and h")
                v=row["result"]
                kind=result_state(v)
                source_categories[kind]+=1
                carry=row["reused_from"]
                if carry is None:
                    fresh[receipt_key]={"case":case,"result":v}
                    for counter in ("prefixes","options"):
                        result_charges[counter]+=v[counter]
                else:
                    need(case.endswith("-L5") and carry==case[0]+"-L2"
                         and known[carry][receipt_key]=={"case":carry,"result":v},
                         "reuse requires exact previously sealed same named source result")
                    checks["source-memo-reuse"]+=1
                if v["witness"] is not None:
                    audit_source_geometry(base,s)
                    weight=witness(base,s,v,graphs[case,"base"])
                    witness_counts["source"]+=1
                    witness_weights["source"]+=weight
            else:
                raise ValueError(("unknown trace record type",t))
            previous=t
    need(trace_hash.hexdigest()==outcome["trace_sha256"]==seal["trace"],"exact sealed trace hash")
    need(memo==fresh,"exact new source memo file omits reused keys")
    need(outcome["target_counts"]==len(walked_targets) and outcome["source_counts"]==len(fresh),
         "report count evaluations and reuse separated")
    eligible=[j for j,row in frames.items() if "R" in row["inventory"]]
    need(list(walked_targets)==eligible[:len(walked_targets)],"exact recorded admissible target count prefix")
    counters=outcome["counters"]
    need(set(counters)==set(CAPS) and all(type(x) is int and 0<=x<=CAPS[k] for k,x in counters.items())
         and counters["raw"]==t_len+m_len and counters["frames"]>=sum(probes.values())+len(fresh)
         and all(counters[k]>=v for k,v in result_charges.items()),"actual finite individual charged counters")
    if outcome["status"]=="COMPLETE":
        need(frozen is not None and outcome["reason"] is None and list(walked_targets)==eligible
             and set(walked_sources)==set(first_source)
             and not any(k.startswith("incomplete-") for k in set(categories)|set(source_categories))
             and counters["frames"]==sum(probes.values())+len(fresh)
             and all(counters[k]==result_charges[k] for k in ("prefixes","options")),
             "full recorded completed menu, source linkage and exact receipt-derived accounting")
    else:
        need(frozen is not None or not walked_targets and not walked_sources,"incomplete preservation")
    raw_names={p.name for p in root.iterdir()}
    need(raw_names=={"OUTCOME.json","SOURCE_COUNTS.json","SEAL.json","trace.jsonl"},
         "small sealed artifact file inventory")
    known[case]=memo
    native=seal["native"]
    booked=seal["booked"]
    total=t_len+m_len+o_len+s_len
    retained=seal["retained_booked"]
    expected={"read":native["read"]+retained+2*MIB,"write":native["write"]+2*MIB,
              "cpu":native["cpu"]+0.75,"wall":native["wall"]+0.75}
    need(native["active_process_limit"]==1 and native["memory_limit"]==GIB
         and 0<native["peak_commit"]<=GIB and expected==booked
         and all(type(v) in (int,float) and 0<=v<=NATIVE[k] for k,v in booked.items())
         and total<=retained==t_len+m_len+o_len+4096<=CAPS["raw"],
         "observed native containment and conservative sealed receipt booking")
    return {"case":case,"terminal":outcome["status"],"base_frames":len(sources),"target_frames":len(frames),
            "admissible_targets":len(eligible),"counted_targets":len(walked_targets),"actual_probe_records":dict(probes),
            "unvisited_admissible_target_counts":len(eligible)-len(walked_targets),
            "count_results":dict(categories),"source_result_events":dict(source_categories),
            "witness_counts":dict(witness_counts),"literal_witness_edge_checks":dict(witness_weights),
            "checked_positive_lanes":dict(checks),"outside_guard_reason_occurrences":dict(off_guard_spectrum),
            "metered_scientific":counters,"native_booked":booked,"native_peak_commit":native["peak_commit"],
            "raw_file_lengths":{"trace.jsonl":t_len,"OUTCOME.json":o_len,"SOURCE_COUNTS.json":m_len,"SEAL.json":s_len},
            "raw_file_hashes":{"trace.jsonl":seal["trace"],"OUTCOME.json":o_sha,"SOURCE_COUNTS.json":m_sha,"SEAL.json":s_sha},
            "retained_bytes":total,"retained_booked":retained,"positive_frames":positive_frames}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "auditor actual isolated standalone entry")
    need(len(sys.argv)==2,"one fresh isolated audit receipt output")
    output=Path(sys.argv[1]).resolve()
    folder=(ROOT/"runs"/"d379-independent-audit").resolve()
    need(output.parent==folder and not output.exists(),"fresh ignored output path")
    native=Native()
    before=native.sample()
    try:
        roster,roster_sha,roster_len=files(D/"FROZEN_ROSTER.json")
        freeze,freeze_sha,freeze_len=files(D/"SOURCE_FREEZE.json")
        release,release_sha,release_len=files(D/"RELEASE.json")
        observed_read=roster_len+freeze_len+release_len
        graphs=verify_registry(roster)
        need(freeze_sha=="fb669ef002feb9e58dc6d0f6d7d3f68ade33f79bb72b9d0c184468665d4d81cd"
             and release_sha=="29abdc4e6eee111c0554723723b467b3b10d0d37b7b8233115745312a52340fe"
             and freeze["caps"]==CAPS and freeze["native"]==NATIVE
             and freeze["cases"]=={c:r["target"]["topology_sha256"] for c,r in EXPECTED.items()}
             and release["cases"]==list(EXPECTED) and release["envelope"]=="I"
             and release["status"]=="D1_EXECUTED_INDEPENDENTLY_REVIEWED",
             "sealed actual caps, roster and reviewed release")
        group=release["group"]
        need(type(group) is str and group=="d379-initial-v3",
             "only actual initial D379 declared output root is authorized")
        run=ROOT/"runs"/group
        inputs={}
        for file,digest in release["files"].items():
            need(Path(file).name==file,"reviewed gate file path")
            data=(D/file).read_bytes()
            observed_read+=len(data)
            inputs[file]=sha256(data).hexdigest()
            need(inputs[file]==digest,"exact release-gate file bytes")
        journal=(run/"JOURNAL.jsonl").read_bytes()
        observed_read+=len(journal)
        need(journal.endswith(b"\n"),"closed ordered controller journal")
        sequence=[json.loads(row) for row in journal.splitlines()]
        need(len(sequence)%2==0 and 0<len(sequence)<=2*len(EXPECTED),"one actual serial controller window")
        allocations=[]
        results={}
        known={}
        actual_totals=Counter()
        for j,(booking,done) in enumerate(zip(sequence[::2],sequence[1::2],strict=True)):
            c=list(EXPECTED)[j]
            need(booking=={"event":"book","case":c,"freeze":freeze_sha,"release":release_sha}
                 and done["case"]==c,"exact initial serial case authority")
            if done["event"]!="sealed":
                need(j==len(sequence)//2-1 and done["event"]=="unsealed" and done["conservative"]=={**CAPS,**NATIVE},
                     "unsealed conservatively charged boundary")
                allocations.append({"case":c,"actual_status":"unsealed","charged_as":done["conservative"]})
                actual_totals.update(done["conservative"])
                continue
            entry=audit_one(c,roster[c],done,run,graphs,known)
            results[c]=entry
            observed_read+=entry["retained_bytes"]
            actual_totals.update({**entry["metered_scientific"],**entry["native_booked"],"raw":entry["retained_booked"]})
            allocations.append({"case":c,"actual_status":entry["terminal"]})
        limit={**CAPS,**NATIVE}
        need(all(0<=v<=len(EXPECTED)*limit[k] for k,v in actual_totals.items()),"initial aggregate technical bounds")
        own=Path(__file__).read_bytes()
        observed_read+=len(own)
        after=native.sample()
        disposition="PASS_RETAINED_ONLY" if len(results)==len(EXPECTED) else "PASS_RETAINED_SCOPE_PARTIAL"
        report={"status":disposition,"scope":"All sealed initial D379 retained positives and source reuse records, frozen trace framing and reservations, original verification, per-case and aggregate native counters. No candidate-menu generation, allocation/DFS execution, coefficient recomputation, or prior raw archive.",
                "audit_source_sha256":sha256(own).hexdigest(),"roster_sha256":roster_sha,"source_freeze_sha256":freeze_sha,
                "release_sha256":release_sha,"checked_release_files":inputs,"controller_sha256":sha256(journal).hexdigest(),
                "serial_bookings":allocations,"cases":results,"untouched_originals":list(EXPECTED)[len(allocations):],
                "science_native_and_retention_booked":dict(actual_totals),"logical_input":observed_read,
                "native_start":before,"native_prewrite":after}
        data=packed(report)
        need(len(data)<16*MIB,"bounded documentary audit receipt")
        with output.open("xb") as f:
            f.write(data)
        print(disposition,len(data),sha256(data).hexdigest(),flush=True)
    except Exception:
        print("AUDIT_SUPPORT_FAILURE_NATIVE",before,native.sample(),flush=True)
        raise

if __name__=="__main__":
    main()
