from types import SimpleNamespace

import pytest

from src.services.facial_analyzer import FacialAnalyzer


def test_left_and_right_blendshapes_are_averaged():
    scores = {
        "mouthSmileLeft": 0.8,
        "mouthSmileRight": 0.6,
        "mouthFrownLeft": 0.2,
        "mouthFrownRight": 0.0,
        "browDownLeft": 0.4,
        "browDownRight": 0.5,
        "jawOpen": 1.0,
    }
    shapes = [SimpleNamespace(category_name=name, score=value) for name, value in scores.items()]

    metrics = FacialAnalyzer().analyze_face(shapes)

    assert metrics.to_dict() == pytest.approx({"smile": 0.7, "frown": 0.1, "brow_down": 0.45})
