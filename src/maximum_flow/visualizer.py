"""Visual interface to demonstrate maximum flow."""

import pygame  # ty: ignore[unresolved-import]

from maximum_flow.flow_pipes import capacity

WIDTH, HEIGHT = 900, 600

BACKGROUND = (250, 250, 247)
NODE_COLOR = (206, 203, 246)
TEXT_COLOR = (40, 40, 40)

NODE_RADIUS = 20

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


def main() -> None:
    assert set(positions) == set(capacity)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    font = pygame.font.Font(None, 32)
    clock = pygame.time.Clock()

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BACKGROUND)
        draw_nodes(screen, font)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
