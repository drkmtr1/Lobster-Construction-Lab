"""Linear implication-graph construction and named binary residual decisions."""


class Formula:
    def __init__(self, choices, charge):
        self.out = [[] for _ in range(2 * choices)]
        self.back = [[] for _ in self.out]
        self.clauses = []
        self.charge = charge

    def fresh(self):
        self.charge(6)
        positive = len(self.out) + 1
        self.out.extend(([], []))
        self.back.extend(([], []))
        return positive

    def add(self, a, b):
        self.charge(10)
        self.clauses.append((a, b))
        self.out[a ^ 1].append(b)
        self.back[b].append(a ^ 1)
        self.out[b ^ 1].append(a)
        self.back[a].append(b ^ 1)

    def at_most_one(self, literals):
        self.charge(1 + len(literals))
        if len(literals) < 2:
            return
        previous = None
        for literal in literals:
            flag = self.fresh()
            self.add(literal ^ 1, flag)
            if previous is not None:
                self.add(previous ^ 1, flag)
                self.add(previous ^ 1, literal ^ 1)
            previous = flag

    def decide(self):
        """Iterative Kosaraju; component numbers increase along the condensation."""
        size = len(self.out)
        self.charge(2 + 4 * size)
        seen = [False] * size
        order = []
        for root in range(size):
            self.charge()
            if seen[root]:
                continue
            seen[root] = True
            stack = [(root, iter(self.out[root]))]
            while stack:
                self.charge()
                vertex, neighbors = stack[-1]
                child = next(neighbors, None)
                if child is None:
                    order.append(vertex)
                    stack.pop()
                elif not seen[child]:
                    seen[child] = True
                    stack.append((child, iter(self.out[child])))
        rank = [-1] * size
        for i, root in enumerate(reversed(order)):
            self.charge()
            if rank[root] >= 0:
                continue
            rank[root] = i
            stack = [root]
            while stack:
                vertex = stack.pop()
                self.charge(1 + len(self.back[vertex]))
                for child in self.back[vertex]:
                    if rank[child] < 0:
                        rank[child] = i
                        stack.append(child)
        self.charge(2 * size + len(self.clauses))
        if any(rank[i] == rank[i ^ 1] for i in range(0, size, 2)):
            return None
        result = [r > rank[i ^ 1] for i, r in enumerate(rank)]
        if not all(result[a] or result[b] for a, b in self.clauses):
            raise ValueError("SCC model fails exact clauses")
        return result


def residual(n, rows, charge):
    """Each row consists of zero to two distinct (label, literal weight) choices."""
    charge(1 + 6 * n + 3 * len(rows))
    if any(not options for options in rows):
        return None
    label_groups = [[] for _ in range(n)]
    weight_groups = [[] for _ in range(n)]
    formula = Formula(len(rows), charge)
    for i, options in enumerate(rows):
        charge(1 + 4 * len(options))
        if len(options) == 1:
            formula.add(2*i, 2*i)
        for j, (x, d) in enumerate(options):
            literal = 2*i + j
            label_groups[x].append(literal)
            weight_groups[d].append(literal)
    for group in (*label_groups, *weight_groups):
        formula.at_most_one(group)
    model = formula.decide()
    if model is None:
        return None
    charge(2 * len(rows))
    return [int(model[2*i+1]) for i in range(len(rows))]
