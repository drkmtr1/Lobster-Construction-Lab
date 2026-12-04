"""Exact BFS and raw replayable state/edge records for an admitted repair lane."""
import struct
import time

from core import Moves, checker, discrepancy, energy, indexed, require, save, validated_labels, weights, witnesses


class Trace:
    def __init__(self, out, m):
        self.states_format = struct.Struct(f"<{m+1}s{m}siB")
        self.moves_format = struct.Struct("<IIB")
        self.scans_format = struct.Struct("<IB")
        self.path = out
        self.count = 0

    def __enter__(self):
        from contextlib import ExitStack
        self.stack = ExitStack()
        try:
            self.states, self.moves, self.scans = [
                self.stack.enter_context((self.path/name).open("xb", buffering=0))
                for name in ("states.bin", "moves.bin", "scans.bin")]
        except Exception:
            self.stack.close()
            raise
        return self

    def __exit__(self, *args):
        return self.stack.__exit__(*args)

    def write(self, stream, data):
        # At worst 20k records and 250k legal moves fit far below 7 MiB.
        require(self.count+len(data) <= 7*(1<<20), "TRACE_HARD_BOUND")
        require(stream.write(data) == len(data), "SHORT_RAW_WRITE")
        self.count += len(data)

    def state(self, labels, d, parent, pair):
        self.write(self.states, self.states_format.pack(bytes(labels), bytes(x+128 for x in d), parent, pair))

    def move(self, i, j, pair):
        self.write(self.moves, self.moves_format.pack(i,j,pair))

    def scan(self, i, done):
        self.write(self.scans, self.scans_format.pack(i,done))


class Plateaus:
    def __init__(self):
        self.parent = []
        self.size = []

    def add(self):
        self.parent.append(len(self.parent))
        self.size.append(1)

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def join(self, a, b):
        a, b = self.root(a), self.root(b)
        if a != b:
            if self.size[a] < self.size[b]:
                a,b = b,a
            self.parent[b] = a
            self.size[a] += self.size[b]

    def summary(self, states, scans, lower):
        groups = {}
        for i, state in enumerate(states):
            root = self.root(i)
            if root not in groups:
                groups[root] = {"representative": i, "size":0, "complete":True,
                                "phi":state[4], "observed_lower_exit":None}
            row = groups[root]
            row["size"] += 1
            row["complete"] &= scans[i]
            if i in lower and row["observed_lower_exit"] is None:
                row["observed_lower_exit"] = [i,*lower[i]]
        members = [self.root(i) for i in range(len(states))]
        sinks = [row for row in groups.values() if row["phi"] and row["complete"]
                 and row["observed_lower_exit"] is None]
        return groups, members, sinks


def classify(lane, d, old_phi):
    return energy(d) <= old_phi and (lane == "B" or min(d, default=0) >= 0)


def run(row, labels, lane, cap, out):
    names, edges = indexed(row["original"])
    m = len(edges)
    labels = validated_labels(labels, len(names))
    ws = weights(edges, labels)
    d = discrepancy(ws, m)
    require(lane in {"A","B"} and classify(lane, d, energy(d)), "SEED_OUTSIDE_LANE")
    moves = Moves(edges, len(names))
    start_wall, start_cpu = time.monotonic(), time.process_time()
    states = [(labels, ws, d, None, energy(d), None)]
    seen = {labels:0}
    plateau = Plateaus()
    plateau.add()
    scans = [False]
    lower = {}
    attempts, expanded, cursor = 0, 0, 0
    rejected, duplicates = 0, 0
    reason = None
    goal = 0 if not energy(d) else None
    pair_cursor = 0

    def external_reason():
        if (out/"stop.request").exists():
            return "interruption"
        if time.process_time()-start_cpu >= cap["worker_cpu_s"]:
            return "worker_cpu"
        if time.monotonic()-start_wall >= cap["worker_wall_s"]:
            return "worker_wall"
        return None

    with Trace(out,m) as trace:
        trace.state(labels,d,-1,255)
        (out/"ready").open("xb").close()
        # Only this dispatch is used to force a cooperative boot interruption during admission.
        while cap["hold_for_stop"] and reason is None:
            reason = external_reason()
            if reason is None:
                time.sleep(.025)
        while cursor < len(states) and goal is None and reason is None:
            reason = external_reason()
            if reason is not None:
                break
            if expanded == cap["expanded"]:
                reason = "expansion_cap"
                break
            vector, old_w, old_d, _, phi, _ = states[cursor]
            completed_pairs = 0
            pair_cursor = 0
            expanded += 1
            for pair in range(len(moves.pairs)):
                pair_cursor = pair
                if pair % 16 == 0:
                    reason = external_reason()
                if attempts == cap["transitions"]:
                    reason = reason or "transition_cap"
                if attempts+1 == cap["generated"]:
                    reason = reason or "generated_cap"
                if reason is not None:
                    break
                attempts += 1
                candidate, new_w, new_d = moves.swap(vector, old_w, old_d, pair)
                new_phi = energy(new_d)
                if not classify(lane,new_d,phi):
                    rejected += 1
                    completed_pairs += 1
                    continue
                nxt = seen.get(candidate)
                if nxt is None:
                    if len(states) == cap["retained"]:
                        reason = "retained_cap"
                        break
                    nxt = len(states)
                    trace.state(candidate,new_d,cursor,pair)
                    seen[candidate] = nxt
                    states.append((candidate,new_w,new_d,cursor,new_phi,pair))
                    scans.append(False)
                    plateau.add()
                else:
                    duplicates += 1
                trace.move(cursor,nxt,pair)
                completed_pairs += 1
                if new_phi == phi:
                    plateau.join(cursor,nxt)
                else:
                    lower.setdefault(cursor,(nxt,pair))
                if new_phi == 0:
                    goal = nxt
                    break
            pair_cursor = completed_pairs
            trace.scan(cursor,completed_pairs)
            scans[cursor] = completed_pairs == len(moves.pairs)
            if scans[cursor]:
                cursor += 1
                pair_cursor = 0
            if reason is not None or goal is not None:
                break
        trace_bytes = trace.count
    groups, member_roots, sinks = plateau.summary(states,scans,lower)
    path = []
    certificates = None
    if goal is not None:
        index = goal
        while index is not None:
            vector, concrete_weights, d, parent, phi, pair = states[index]
            # Full recomputation verifies the retained path without repeating its traversal.
            require(concrete_weights == weights(edges,vector) and d == discrepancy(concrete_weights,m),
                    "PATH_INCREMENTAL_MISMATCH")
            literal_pair = None if pair is None else [names[k] for k in moves.pairs[pair]]
            path.append({"index":index,"labels":vector,"weights":concrete_weights,"discrepancy":d,
                         "phi":phi,"swap":literal_pair})
            index = parent
        path.reverse()
        certificates = witnesses(row,states[goal][0],checker())
    disposition = "PROVISIONAL_POSITIVE" if goal is not None else (
        "INCOMPLETE" if reason is not None else "PRIMARY_EXHAUSTED")
    components = [[key,row["representative"],row["size"],row["complete"],row["phi"],
                   row["observed_lower_exit"]] for key,row in groups.items()]
    save(out/"plateaus.json",{"root_by_state":member_roots,"components":components,
                             "columns":["root","representative","size","complete","phi","known_lower_exit"],
                             "complete_closed_positive":[row["representative"] for row in sinks]})
    result = {"id":row["id"],"original_digest":row["digest"],"lane":lane,
              "disposition":disposition,"reason":reason,"states_retained":len(states),
              "states_generated":attempts+1,"states_expanded":expanded,"expanded_completely":sum(scans),
              "attempted_transitions":attempts,"rejected":rejected,"admissible_duplicates":duplicates,
              "cursor":{"state":cursor,"next_uncommitted_pair":pair_cursor,"pending_end":len(states),
                        "blocking_pair_was_counted":reason=="retained_cap"},
              "plateaus":{"total":len(groups),"closed_positive":len(sinks),
                          "incompletely_scanned":sum(not x["complete"] for x in groups.values())},
              "trace_bytes":trace_bytes,"moves_per_state":len(moves.pairs),
              "worker_cpu_s":round(time.process_time()-start_cpu,4),
              "worker_wall_s":round(time.monotonic()-start_wall,4),
              "path_indices":[row["index"] for row in path],
              "certificates":certificates}
    save(out/"result.json",result)
    require(sum(p.stat().st_size for p in out.iterdir() if p.is_file()) <= 6*(1<<20),
            "BOUND_RAW_PAYLOAD")
    return result
