"""Distances between points of a face that do not change with its size, its place or its tilt.

`web/src/face/shape.ts` computes the same ones, and a test compares both.
"""

import numpy as np
from numpy.typing import NDArray

Points = NDArray[np.float64]

FOREHEAD, CHIN = 10, 152
CHEEKS = (234, 454)
OUTER_EYES, INNER_EYES = (33, 263), (133, 362)
UPPER_LIDS, LOWER_LIDS = (159, 386), (145, 374)
INNER_BROWS, OUTER_BROWS = (107, 336), (70, 300)
MOUTH_CORNERS = (61, 291)
UPPER_LIP, LOWER_LIP = 13, 14


def _unit(vector: Points) -> Points:
    unit: Points = vector / np.linalg.norm(vector)
    return unit


def shape_of(points: Points) -> dict[str, float]:
    """`points` are MediaPipe's 478, with the three coordinates in pixels."""
    across = _unit(points[OUTER_EYES[1]] - points[OUTER_EYES[0]])
    tall = points[FOREHEAD] - points[CHIN]
    up = _unit(tall - across * (tall @ across))
    heights = points @ up / np.linalg.norm(tall)
    sides = points @ across / np.linalg.norm(points[CHEEKS[1]] - points[CHEEKS[0]])

    def height(*places: int) -> float:
        return float(np.mean([heights[place] for place in places]))

    def width(places: tuple[int, int]) -> float:
        return float(sides[places[1]] - sides[places[0]])

    return {
        "browGap": width(INNER_BROWS),
        "cornersUp": height(*MOUTH_CORNERS) - height(UPPER_LIP, LOWER_LIP),
        "eyeOpening": height(*UPPER_LIDS) - height(*LOWER_LIDS),
        "innerBrowHeight": height(*INNER_BROWS) - height(*INNER_EYES),
        "lipsApart": height(UPPER_LIP) - height(LOWER_LIP),
        "mouthWidth": width(MOUTH_CORNERS),
        "outerBrowHeight": height(*OUTER_BROWS) - height(*OUTER_EYES),
    }
