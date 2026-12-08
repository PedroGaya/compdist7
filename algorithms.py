import random
from collections import deque
from dataclasses import dataclass


@dataclass
class SearchResult:
    found: bool
    messages: int
    nodes_involved: int
    holder: str | None = None


@dataclass
class TraceEntry:
    step: int
    kind: str
    from_node: str
    to_node: str
    ttl_remaining: int | None


def _trace(trace, kind, src, dst, ttl_remaining):
    if trace is None:
        return
    trace.append(TraceEntry(len(trace) + 1, kind, src, dst, ttl_remaining))


def search(network, source, resource, ttl, algo, trace=None):
    if algo == "flooding":
        return _flooding(network, source, resource, ttl, informed=False, trace=trace)
    if algo == "informed_flooding":
        return _flooding(network, source, resource, ttl, informed=True, trace=trace)
    if algo == "random_walk":
        return _random_walk(network, source, resource, ttl, informed=False, trace=trace)
    if algo == "informed_random_walk":
        return _random_walk(network, source, resource, ttl, informed=True, trace=trace)
    raise ValueError(f"algoritmo desconhecido: {algo}")


def _flooding(network, source, resource, ttl, informed, trace=None):
    if network.has_resource(source, resource):
        return SearchResult(True, 0, 1, source)
    if informed and resource in network.cache[source]:
        return SearchResult(True, 0, 1, network.cache[source][resource])

    messages = 0
    involved = {source}
    seen = {source}
    queue = deque()

    for nb in network.neighbors(source):
        messages += 1
        _trace(trace, "query", source, nb, ttl - 1)
        queue.append((nb, [source, nb], ttl - 1))

    response_path = None
    holder = None

    while queue:
        node, path, remaining = queue.popleft()
        if node in seen:
            continue
        seen.add(node)
        involved.add(node)

        if network.has_resource(node, resource):
            holder, response_path = node, path
            break
        if informed and resource in network.cache[node]:
            holder, response_path = network.cache[node][resource], path
            _trace(trace, "cache_hit", node, holder, None)
            break

        if remaining <= 0:
            continue

        prev = path[-2] if len(path) >= 2 else None
        for nb in network.neighbors(node):
            if nb == prev:
                continue
            messages += 1
            _trace(trace, "query", node, nb, remaining - 1)
            queue.append((nb, path + [nb], remaining - 1))

    if response_path is None:
        return SearchResult(False, messages, len(involved))

    if informed:
        for n in response_path:
            network.cache[n][resource] = holder
        network.cache[source][resource] = holder

    for i in range(len(response_path) - 1, 0, -1):
        _trace(trace, "reply", response_path[i], response_path[i - 1], None)
    messages += len(response_path) - 1

    return SearchResult(True, messages, len(involved), holder)


def _random_walk(network, source, resource, ttl, informed, trace=None):
    if network.has_resource(source, resource):
        return SearchResult(True, 0, 1, source)
    if informed and resource in network.cache[source]:
        return SearchResult(True, 0, 1, network.cache[source][resource])

    messages = 0
    involved = {source}
    path = [source]
    current = source
    prev = None

    for step in range(ttl):
        candidates = [n for n in network.neighbors(current) if n != prev]
        if not candidates:
            break
        nxt = random.choice(candidates)
        messages += 1
        _trace(trace, "query", current, nxt, ttl - step - 1)
        involved.add(nxt)
        path.append(nxt)
        prev, current = current, nxt

        if network.has_resource(current, resource):
            holder = current
        elif informed and resource in network.cache[current]:
            holder = network.cache[current][resource]
            _trace(trace, "cache_hit", current, holder, None)
        else:
            continue

        if informed:
            for n in path:
                network.cache[n][resource] = holder
        for i in range(len(path) - 1, 0, -1):
            _trace(trace, "reply", path[i], path[i - 1], None)
        messages += len(path) - 1
        return SearchResult(True, messages, len(involved), holder)

    return SearchResult(False, messages, len(involved))