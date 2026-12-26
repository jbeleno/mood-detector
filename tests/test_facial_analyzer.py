from types import SimpleNamespace

import pytest

from src.services.facial_analyzer import FacialAnalyzer
from src.utils.landmarks import FACIAL_LANDMARKS as IDX


def face(corner_y: float) -> list:
    """478 points at the centre, with a mouth whose corners sit at `corner_y`."""
    points = [SimpleNamespace(x=0.5, y=0.5) for _ in range(478)]
    for index, x in zip(IDX.MOUTH_CORNERS + IDX.MOUTH_INNER_CORNERS, (0.4, 0.6, 0.42, 0.58), strict=True):
        points[index] = SimpleNamespace(x=x, y=corner_y)
    points[IDX.MOUTH_CENTER_UPPER[0]] = SimpleNamespace(x=0.5, y=0.69)
    points[IDX.MOUTH_CENTER_LOWER[0]] = SimpleNamespace(x=0.5, y=0.71)
    return points


def test_raised_corners_give_a_positive_curve():
    assert FacialAnalyzer().calculate_mouth_curve(face(corner_y=0.66)) > 0


def test_dropped_corners_give_a_negative_curve():
    assert FacialAnalyzer().calculate_mouth_curve(face(corner_y=0.76)) < 0


def test_eyebrows_above_the_eyes_give_a_negative_position():
    points = face(corner_y=0.7)
    for index in (70, 63, 105, 300, 293, 334):
        points[index] = SimpleNamespace(x=0.5, y=0.35)
    for index in IDX.LEFT_EYE_TOP + IDX.RIGHT_EYE_TOP:
        points[index] = SimpleNamespace(x=0.5, y=0.4)
    points[IDX.NOSE_TIP[0]] = SimpleNamespace(x=0.5, y=0.6)

    assert FacialAnalyzer().calculate_eyebrow_position(points) == pytest.approx(-1.0)
