"""Visual interface to demonstrate maximum flow."""

import string

import pygame  # ty: ignore[unresolved-import]

from maximum_flow.flow_pipes import Network, capacity, max_flow

WIDTH, HEIGHT = 900, 600

BACKGROUND = (250, 250, 247)
NODE_COLOR = (206, 203, 246)
TEXT_COLOR = (40, 40, 40)

NODE_RADIUS = 20

PIPE_COLOR = (215, 213, 205)
WATER_COLOR = (55, 138, 221)
LABEL_COLOR = (90, 90, 90)

ARROW_LENGTH = 16

positions: dict[str, tuple[int, int]] = {  # How big each node's circle is (in pixels)
    "s": (100, 300),
    "A": (300, 150),
    "B": (300, 450),
    "C": (600, 150),
    "D": (600, 450),
    "t": (800, 300),
}


def draw_nodes(screen: pygame.Surface, font: pygame.font.Font) -> None:
    for name, (x, y) in positions.items():
        pygame.draw.circle(screen, NODE_COLOR, (x, y), NODE_RADIUS)
        label = font.render(name, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=(x, y)))


def pipe_width(cap: int) -> int:
    """Return how many pixels thick to draw a pipe with this capacity"""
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
) -> None:
    start, end = edge_points(u, v)
    width = pipe_width(cap)
    direction = (end - start).normalize()
    side = direction.rotate(90)
    arrow_base = end - direction * ARROW_LENGTH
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
    screen: pygame.Surface, font: pygame.font.Font, network: Network, flow: Network
) -> None:
    """Draw every pipe in the network using the given flow."""
    for u, neighbors in network.items():
        for v, cap in neighbors.items():
            draw_pipe(screen, font, u, v, cap, max(0, flow[u][v]))


def solve(network: Network, font: pygame.font.Font) -> tuple[Network, pygame.Surface]:
    """Run the max flow algorithm and render the result as a label."""
    total, flow = max_flow(network, "s", "t")
    label = font.render(f"Maximum flow: {total}", True, TEXT_COLOR)
    return flow, label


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


def main() -> None:
    assert set(positions) == set(capacity)

    network: Network = {u: dict(neighbors) for u, neighbors in capacity.items()}

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    font = pygame.font.Font(None, 32)
    label_font = pygame.font.Font(None, 24)
    clock = pygame.time.Clock()

    flow, _total = solve(network, font)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # noqa: SIM102
                if node_at(event.pos) is None:
                    name = next_node_name(network)
                    network[name] = {}
                    positions[name] = event.pos
                    flow, _total = solve(network, font)

        screen.fill(BACKGROUND)
        draw_pipes(screen, label_font, network, flow)
        draw_nodes(screen, font)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
