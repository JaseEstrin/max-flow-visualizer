"""Step-by-step maximum flow visualizer using the Edmonds-Karp algorithm."""

import itertools
from collections import deque

type Network = dict[str, dict[str, int]]

# The capacity dictionary stores each node's name attached to the description of the edges leaving it.
# This structure is called an 'adjacency map'

capacity = {
    "s": {
        "A": 10,
        "B": 8,
    },  # s is the source node, connecting to nodes A and B. The capacity of the edge from node s to A is 10.
    "A": {"B": 4, "C": 6},
    "B": {"D": 10},
    "C": {"t": 8},
    "D": {"t": 7},
    "t": {},  # The sink is t, because that is where the flow ends. It stores an empty dictionary because it has no outgoing edges.
}


def print_network(graph: Network) -> None:
    """This function prints the network represented by the graph that is passed as a parameter."""
    for node, neighbors in graph.items():
        for neighbor, cap in neighbors.items():
            print(f"{node} -> {neighbor} capacity {cap}")


print_network(capacity)


def make_empty_flow(graph: Network) -> Network:
    """Create a flow of 0 on every edge, in both directions"""
    flow: Network = {
        node: {}
        for node in graph  # Creates a copied instance of the graph parameter with only the keys retained.
    }
    for node, neighbors in graph.items():  # Fills those empty keys with zeroes.
        for (neighbor,) in neighbors:
            flow[node][neighbor] = 0
            flow[neighbor][node] = 0
    return flow


def residual(graph: Network, flow: Network, u: str, v: str) -> int:
    """Return how much more flow can be sent from u to v right now."""
    return graph[u].get(v, 0) - flow[u][v]


def build_path(parent: dict[str, str], source: str, sink: str) -> list[str]:
    """Follow the parent links back from the sink to rebuild the path"""
    path = [sink]
    while path[-1] != source:
        path.append(
            parent[path[-1]]
        )  # walks backwards starting at the sink and ending at the source, appending each node to path
    path.reverse()  # path is constructed in reverse order, so the .reverse() function reverts it to its original order
    return path


def find_augmenting_path(
    graph: Network, flow: Network, source: str, sink: str
) -> list[str] | None:
    """
    Find the shortest path from source to sink with spare capacity on every edge
    using a breadth-first search (BFS). Returns None if there is no such path.
    """
    parent: dict[str, str] = {source: source}
    queue: deque[str] = deque([source])

    while queue:
        u = queue.popleft()
        for v in flow[u]:
            if v not in parent and residual(graph, flow, u, v) > 0:
                parent[v] = u
                if v == sink:
                    return build_path(parent, source, sink)
                queue.append(v)

    return None


def bottleneck(graph: Network, flow: Network, path: list[str]) -> int:
    """Return the smallest residual capacity of any edge on the path"""
    return min(residual(graph, flow, u, v) for u, v in itertools.pairwise(path))


def augment(flow: Network, path: list[str], amount: int) -> None:
    """Send amount units of flow along the path, updating both directions."""
    for u, v in itertools.pairwise(path):
        flow[u][v] += amount
        flow[v][u] -= amount


def max_flow(graph: Network, source: str, sink: str) -> tuple[int, Network]:
    """
    Run the Edmonds-Karp algorithm and return the maximum flow value
    together with the flow on every edge.
    """
    flow = make_empty_flow(graph)
    total = 0

    while True:
        path = find_augmenting_path(
            graph, flow, source, sink
        )  # Search the residual graph
        if path is None:
            break  # No path from the source means that the flow is already maximum
        amount = bottleneck(graph, flow, path)
        augment(flow, path, amount)
        total += amount
        print(f"Path {' -> '.join(path)} carries {amount}. Total is now {total}.")

    return total, flow


def reachable_from(graph: Network, flow: Network, source: str) -> set[str]:
    """
    Return every node that can still be reached from the source
    using edges with spare capacity.
    """
    reached = {source}
    queue = deque([source])

    while queue:
        u = queue.popleft()
        for v in flow[u]:
            if v not in reached and residual(graph, flow, u, v) > 0:
                reached.add(v)
                queue.append(v)

    return reached


def min_cut(
    graph: Network, flow: Network, source: str
) -> tuple[set[str], list[tuple[str, str]]]:
    """Return the source side of a minimum cut and the edges that cross it."""
    source_side = reachable_from(graph, flow, source)
    cut_edges = [(u, v) for u in source_side for v in graph[u] if v not in source_side]
    return source_side, cut_edges


if __name__ == "__main__":
    flow = make_empty_flow(capacity)
    print(residual(capacity, flow, "s", "A"))  # 10
    print(residual(capacity, flow, "A", "s"))  # 0

    flow["s"]["A"] = 4
    flow["A"]["s"] = 4
    print(residual(capacity, flow, "s", "A"))  # 6
    print(residual(capacity, flow, "A", "s"))  # -4

    flow = make_empty_flow(capacity)
    print(find_augmenting_path(capacity, flow, "s", "t"))  # ['s', 'A', 'C', 't']

    flow["s"]["A"] = 10
    flow["A"]["s"] = -10
    print(find_augmenting_path(capacity, flow, "s", "t"))  # ['s', 'B', 'D', 't']

    total, flow = max_flow(capacity, "s", "t")
    print("Maximum flow:", total)  # Maximum flow: 13

    total, flow = max_flow(capacity, "s", "t")
    source_side, cut_edges = min_cut(capacity, flow, "s")

    cut_capacity = sum(capacity[u][v] for u, v in cut_edges)

    print("Maximum flow:", total)  # Maximum flow: 13
    print("Source side:", sorted(source_side))  # Source side: ['A', 'B', 'D', 's']
    print("Cut edges:", cut_edges)  # Cut edges: [('D', 't'), ('A', 'C')]
    print("Cut capacity:", cut_capacity)  # Cut capacity: 13
