import cv2
import numpy as np
from pixelsbot.vision import find_templates

def test_finds_template(tmp_path):
    template = np.zeros((8, 8), dtype=np.uint8)
    template[2:6, 2:6] = 255
    assert cv2.imwrite(str(tmp_path / "marker.png"), template)
    frame = np.zeros((30, 40, 3), dtype=np.uint8)
    frame[10:18, 15:23] = cv2.cvtColor(template, cv2.COLOR_GRAY2BGR)
    matches = find_templates(frame, tmp_path, 0.99)
    assert len(matches) == 1
    assert (matches[0].x, matches[0].y) == (15, 10)

def test_missing_template_dir(tmp_path):
    assert find_templates(np.zeros((20,20,3), dtype=np.uint8), tmp_path / "absent") == []
