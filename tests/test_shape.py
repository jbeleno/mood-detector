import json

import numpy as np
import pytest

from mood.faces import ROOT, gestures_of
from mood.shape import shape_of

CASE = json.loads((ROOT / "web" / "src" / "face" / "shape.test.json").read_text())


def test_the_case_that_the_page_checks_comes_from_here():
    points = np.zeros((478, 3))
    points[CASE["places"]] = CASE["points"]
    pixels = points * (CASE["width"], CASE["height"], CASE["width"])
    assert shape_of(pixels) == pytest.approx(CASE["shape"], abs=1e-6)


def test_a_laugh_has_its_corners_higher_than_a_sad_face():
    examples = ROOT / "web" / "public" / "examples"
    laugh, grief = gestures_of([examples / "1855-pierrot.jpg", examples / "1872-pena.jpg"])
    assert laugh["cornersUp"] > grief["cornersUp"]
    assert laugh["mouthWidth"] > grief["mouthWidth"]
    assert laugh["mouthSmile"] > grief["mouthSmile"]
