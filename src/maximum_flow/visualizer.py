"""Pygame visualizer for the max flow algorithm in flow_pipes.py."""

import string

import pygame  # ty: ignore[unresolved-import]

from maximum_flow.flow_pipes import Network, capacity, max_flow, min_cut

WIDTH, HEIGHT = 900, 600

BACKGROUND = (250, 250, 247)
NODE_COLOR = (206, 203, 246)
TEXT_COLOR = (40, 40, 40)
PIPE_COLOR = (215, 213, 205)
WATER_COLOR = (55, 138, 221)
LABEL_COLOR = (90, 90, 90)
SOURCE_SIDE_COLOR = (181, 212, 244)
SINK_SIDE_COLOR = (245, 196, 179)
CUT_COLOR = (216, 90, 48)

NODE_RADIUS = 28
ARROW_LENGTH = 16

positions: dict[str, tuple[int, int]] = {
    "s": (100, 300),
    "A": (300, 150),
    "B": (300, 450),
    "C": (600, 150),
    "D": (600, 450),
    "t": (800, 300),
}


def draw_nodes(
    screen: pygame.Surface, font: pygame.font.Font, source_side: set[str] | None
) -> None:
    """Draw every node, coloured by its side of the minimum cut if one is given."""
    for name, (x, y) in positions.items():
        if source_side is None:
            color = NODE_COLOR
        elif name in source_side:
            color = SOURCE_SIDE_COLOR
        else:
            color = SINK_SIDE_COLOR
        pygame.draw.circle(screen, color, (x, y), NODE_RADIUS)
        label = font.render(name, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=(x, y)))


def pipe_width(cap: int) -> int:
    """Return how many pixels thick to draw a pipe with this capacity."""
    return 6 + 2 * cap


def edge_points(u: str, v: str) -> tuple[pygame.Vector2, pygame.Vector2]:
    """Return the points where the pipe from u to v meets the edge of each node."""
    start = pygame.Vector2(positions[u])
    end = pygame.Vector2(positions[v])
    direction = (end - start).normalize()
    return start + direction * NODE_RADIUS, end - direction * NODE_RADIUS


def draw_pipe(
    screen: pygame.Surface,
    font: pygame.font.Font,
    u: str,
    v: str,
    cap: int,
    amount: int,
    in_cut: bool,
) -> None:
    """Draw the pipe from u to v, its water level, arrowhead and label."""
    start, end = edge_points(u, v)
    width = pipe_width(cap)
    direction = (end - start).normalize()
    side = direction.rotate(90)
    arrow_base = end - direction * ARROW_LENGTH

    # A wider red line underneath leaves a red border around cut pipes.
    if in_cut:
        pygame.draw.line(screen, CUT_COLOR, start, arrow_base, width + 8)

    pygame.draw.line(screen, PIPE_COLOR, start, arrow_base, width)
    if amount > 0:
        water_width = max(2, round(width * amount / cap))
        pygame.draw.line(screen, WATER_COLOR, start, arrow_base, water_width)

    half = width / 2 + 4
    tip_color = WATER_COLOR if amount > 0 else LABEL_COLOR
    pygame.draw.polygon(
        screen, tip_color, [end, arrow_base + side * half, arrow_base - side * half]
    )

    middle = (start + end) / 2
    label = font.render(f"{amount}/{cap}", True, LABEL_COLOR)
    label_pos = middle + side * (width / 2 + 14)
    screen.blit(label, label.get_rect(center=label_pos))


def draw_pipes(
    screen: pygame.Surface,
    font: pygame.font.Font,
    network: Network,
    flow: Network,
    cut_edges: set[tuple[str, str]],
) -> None:
    """Draw every pipe in the network, outlining the ones in cut_edges."""
    for u, neighbors in network.items():
        for v, cap in neighbors.items():
            draw_pipe(screen, font, u, v, cap, max(0, flow[u][v]), (u, v) in cut_edges)


def node_at(point: tuple[int, int]) -> str | None:
    """Return the name of the node under the given point, or None if there isn't one."""
    for name, center in positions.items():
        if pygame.Vector2(center).distance_to(point) <= NODE_RADIUS:
            return name
    return None


def next_node_name(network: Network) -> str:
    """Return the first capital letter that isn't already a node name."""
    for letter in string.ascii_uppercase:
        if letter not in network:
            return letter
    raise ValueError("No more node names available")


def change_capacity(network: Network, u: str, v: str, change: int) -> None:
    """Add change to the capacity of the pipe from u to v,
    removing the pipe if its capacity drops to 0 or below."""
    new_cap = network[u].get(v, 0) + change
    if new_cap > 0:
        network[u][v] = new_cap
    else:
        network[u].pop(v, None)


def clear_network(network: Network) -> None:
    """Remove every pipe, and every node except the source and sink."""
    for name in list(network):
        if name in ("s", "t"):
            network[name].clear()
        else:
            del network[name]
            del positions[name]


def solve(
    network: Network, font: pygame.font.Font
) -> tuple[Network, pygame.Surface, set[str], set[tuple[str, str]]]:
    """Run the max flow algorithm, find a minimum cut, and render both as a label."""
    total, flow = max_flow(network, "s", "t")
    source_side, cut_list = min_cut(network, flow, "s")
    cut_edges = set(cut_list)

    # Max-flow min-cut theorem: these must always be equal.
    cut_capacity = sum(network[u][v] for u, v in cut_edges)
    assert total == cut_capacity

    label = font.render(
        f"Maximum flow: {total}   Minimum cut: {cut_capacity}", True, TEXT_COLOR
    )
    return flow, label, source_side, cut_edges


def main() -> None:
    assert set(positions) == set(capacity)

    # Copy both layers so editing never changes the original example.
    network: Network = {u: dict(neighbors) for u, neighbors in capacity.items()}

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Flow pipes")
    font = pygame.font.Font(None, 32)
    label_font = pygame.font.Font(None, 24)
    clock = pygame.time.Clock()

    help_label = label_font.render(
        "Click: add node   Left-drag: +1 capacity   Right-drag: -1   "
        "C: clear   M: show cut",
        True,
        LABEL_COLOR,
    )

    flow, total_label, source_side, cut_edges = solve(network, font)
    drag_start: str | None = None
    drag_button = 0
    show_cut = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                clicked = node_at(event.pos)
                if clicked is not None:
                    drag_start = clicked
                    drag_button = event.button
                elif event.button == 1:
                    name = next_node_name(network)
                    network[name] = {}
                    positions[name] = event.pos
                    flow, total_label, source_side, cut_edges = solve(network, font)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == drag_button:
                released = node_at(event.pos)
                if (
                    drag_start is not None
                    and released is not None
                    and released != drag_start
                ):
                    change = 1 if event.button == 1 else -1
                    change_capacity(network, drag_start, released, change)
                    flow, total_label, source_side, cut_edges = solve(network, font)
                drag_start = None
                drag_button = 0

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
                clear_network(network)
                flow, total_label, source_side, cut_edges = solve(network, font)

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                show_cut = not show_cut

        screen.fill(BACKGROUND)
        draw_pipes(screen, label_font, network, flow, cut_edges if show_cut else set())

        if drag_start is not None:
            pygame.draw.line(
                screen, LABEL_COLOR, positions[drag_start], pygame.mouse.get_pos(), 2
            )

        draw_nodes(screen, font, source_side if show_cut else None)
        screen.blit(total_label, (20, 20))
        screen.blit(help_label, (20, HEIGHT - 40))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
