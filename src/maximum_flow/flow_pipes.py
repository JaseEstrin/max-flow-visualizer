"""Step-by-step maximum flow visualizer using the Edmonds-Karp algorithm."""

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
