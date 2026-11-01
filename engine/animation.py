import pygame


class Animation:
    def __init__(
        self,
        frames: list[pygame.Surface],
        frame_duration: float = 0.1,
    ) -> None:
        self.frames = frames
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.elapsed_time = 0.0

    def update(self, dt: float) -> None:
        # TODO:
        # 1. Add dt to elapsed_time
        # 2. Check whether enough time has passed
        # 3. Move to the next frame
        # 4. Return to frame 0 when necessary
        pass

    def get_frame(self) -> pygame.Surface:
        # TODO: Return the current image
        pass