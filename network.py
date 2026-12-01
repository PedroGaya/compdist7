class Network:
    def __init__(self, num_nodes, min_neighbors, max_neighbors, resources, edges):
        self.num_nodes = num_nodes
        self.min_neighbors = min_neighbors
        self.max_neighbors = max_neighbors

        self.resources = {}
        for node, rs in resources.items():
            if isinstance(rs, str):
                rs = [r.strip() for r in rs.split(",") if r.strip()]
            self.resources[node] = set(rs)

        self.edges = []
        self.graph = {n: set() for n in self.resources}
        for e in edges:
            if isinstance(e, str):
                a, b = [x.strip() for x in e.split(",")]
            else:
                a, b = e
            self.edges.append((a, b))
            self.graph.setdefault(a, set()).add(b)
            self.graph.setdefault(b, set()).add(a)
            self.resources.setdefault(a, set())
            self.resources.setdefault(b, set())

        self.cache = {n: {} for n in self.graph}

    def neighbors(self, node):
        return list(self.graph[node])

    def has_resource(self, node, resource):
        return resource in self.resources[node]

    def reset_cache(self):
        for n in self.cache:
            self.cache[n].clear()

    def validate(self):
        errors = []

        if len(self.graph) != self.num_nodes:
            errors.append(
                f"num_nodes={self.num_nodes} != {len(self.graph)} nós declarados"
            )

        for a, b in self.edges:
            if a == b:
                errors.append(f"auto-loop em {a}")
            if a not in self.graph or b not in self.graph:
                errors.append(f"aresta {a}-{b} referencia nó inexistente")

        for node, nbs in self.graph.items():
            d = len(nbs)
            if d < self.min_neighbors:
                errors.append(f"{node}: {d} vizinhos < min_neighbors ({self.min_neighbors})")
            if d > self.max_neighbors:
                errors.append(f"{node}: {d} vizinhos > max_neighbors ({self.max_neighbors})")

        for node, rs in self.resources.items():
            if not rs:
                errors.append(f"{node}: sem recursos")

        if self.graph:
            start = next(iter(self.graph))
            visited = {start}
            stack = [start]
            while stack:
                n = stack.pop()
                for nb in self.graph[n]:
                    if nb not in visited:
                        visited.add(nb)
                        stack.append(nb)
            if len(visited) != len(self.graph):
                errors.append(f"rede particionada: {sorted(set(self.graph) - visited)}")

        if errors:
            raise ValueError("Configuração inválida:\n  - " + "\n  - ".join(errors))