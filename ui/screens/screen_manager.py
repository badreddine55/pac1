from ui.screens.screen import Screen
import pygame
class ScreenManager:
    def __init__(self) -> None:
        self._stack: list[Screen] = []

    @property
    def current(self) -> Screen:
        if not self._stack:
            raise RuntimeError("No active screen in ScreenManager")
        return self._stack[-1]

    def push(self, screen: Screen) -> None:
        self._stack.append(screen)

    def pop(self) -> None:
        if len(self._stack) < 2:
            raise RuntimeError("Cannot pop the last screen from ScreenManager")
        self._stack.pop()

    def switch(self, screen: Screen) -> None:
        if self._stack:
            self._stack[-1] = screen
        else:
            self.push(screen)

    def reset(self, screen: Screen) -> None:
        self._stack.clear()
        self.push(screen)

    def handle_event(self, event: pygame.event.Event) -> None:
        self.current.handle_event(event)

    def update(self, dt: float) -> None:
        self.current.update(dt)
    
    def draw(self) -> None:
        self.current.draw()