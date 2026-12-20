"""Edible pickups: Pacgum (small dot) and SuperPacgum (big dot)."""

import pygame


class Pacgum:
    """A small dot on a grid cell."""

    def __init__(self, master: "Field", x: int, y: int) -> None:
        self.screen = master.screen
        self.renderer = master.renderer
        self.x = x
        self.y = y

        # Share the image loaded by Field
        self.pacgum_imge = master.pacgum_image

    def update(self) -> None:
        pass

    def draw(self) -> None:
        cx, cy = self.renderer.cell_center(self.x, self.y)

        rect = self.pacgum_imge.get_rect(center=(cx, cy))

        self.screen.blit(self.pacgum_imge, rect)


class SuperPacgum:
    """A power pellet on a grid cell."""

    def __init__(self, master: "Field", x: int, y: int) -> None:
        self.screen = master.screen
        self.renderer = master.renderer
        self.x = x
        self.y = y

        # Share the image loaded by Field
        self.super_pacgum_imge = master.super_pacgum_image

    def update(self) -> None:
        pass

    def draw(self) -> None:
        cx, cy = self.renderer.cell_center(self.x, self.y)

        rect = self.super_pacgum_imge.get_rect(center=(cx, cy))

        self.screen.blit(self.super_pacgum_imge, rect)
