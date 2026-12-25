"""CPU-only OpenCV template matching."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from pathlib import Path
import cv2
import numpy as np

@dataclass(frozen=True)
class Detection:
    template: str
    confidence: float
    x: int
    y: int
    width: int
    height: int

    def as_dict(self) -> dict[str, str | float | int]:
        return asdict(self)

def find_templates(frame: np.ndarray, templates_dir: str | Path, threshold: float = 0.90) -> list[Detection]:
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1")
    directory = Path(templates_dir)
    if not directory.exists():
        return []
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    found: list[Detection] = []
    for path in sorted(directory.rglob("*.png")):
        template = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if template is None:
            continue
        h, w = template.shape[:2]
        fh, fw = gray.shape[:2]
        if h > fh or w > fw:
            continue
        result = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
        _, score, _, location = cv2.minMaxLoc(result)
        if float(score) >= threshold:
            found.append(Detection(path.relative_to(directory).as_posix(), float(score), int(location[0]), int(location[1]), int(w), int(h)))
    return found
