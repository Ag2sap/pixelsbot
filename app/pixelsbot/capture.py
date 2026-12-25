"""X11 screenshot capture through MSS; never sends input."""
from __future__ import annotations
import cv2
import mss
import numpy as np

class ScreenCapture:
    def __init__(self, monitor: int = 0) -> None:
        self.monitor = monitor

    def capture(self) -> np.ndarray:
        with mss.mss() as session:
            monitors = session.monitors
            if self.monitor < 0 or self.monitor >= len(monitors):
                raise ValueError(f"Invalid monitor {self.monitor}; available: 0..{len(monitors)-1}")
            shot = session.grab(monitors[self.monitor])
            return cv2.cvtColor(np.asarray(shot), cv2.COLOR_BGRA2BGR)
