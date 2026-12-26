import numpy as np
import pytest

from src.models.emotion_data import EMOTIONS
from src.ui import UIRenderer


@pytest.mark.parametrize("emotion", EMOTIONS)
def test_corner_indicator_is_a_different_face_per_emotion(emotion):
    faces = {}
    for name in EMOTIONS:
        canvas = np.zeros((80, 80, 3), dtype=np.uint8)
        UIRenderer()._draw_face(canvas, name, (40, 40))
        faces[name] = canvas

    assert faces[emotion].any()
    assert all(not np.array_equal(faces[emotion], faces[other]) for other in faces if other != emotion)
