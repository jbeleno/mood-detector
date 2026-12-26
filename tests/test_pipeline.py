"""Runs the real model on a public MediaPipe sample image, without a camera."""

import cv2
import numpy as np

from src.services import (
    EmotionClassifier,
    FaceLandmarkerService,
    FacialAnalyzer,
    ensure_model,
)
from src.ui import UIRenderer

SAMPLE_URL = "https://storage.googleapis.com/mediapipe-assets/portrait.jpg"
SAMPLE_SHA256 = "a6f11efaa834706db23f275b6115058fa87fc7f14362681e6abe14e82749de3e"


def test_sample_portrait_goes_through_the_whole_pipeline(tmp_path):
    sample = ensure_model(tmp_path / "portrait.jpg", SAMPLE_URL, SAMPLE_SHA256)
    image = cv2.imread(str(sample))
    landmarker = FaceLandmarkerService(ensure_model())
    try:
        faces = landmarker.detect(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        empty = landmarker.detect(np.zeros((480, 640, 3), dtype=np.uint8))
    finally:
        landmarker.close()

    assert len(faces) == 1
    assert len(faces[0].landmarks) == 478
    assert len(faces[0].blendshapes) == 52
    assert empty == []

    result = EmotionClassifier().classify_emotion(FacialAnalyzer().analyze_face(faces[0].blendshapes))
    assert result.emotion == "Happy"

    drawn = image.copy()
    renderer = UIRenderer()
    renderer.draw_landmarks(drawn, faces[0].landmarks)
    renderer.draw_contours(drawn, faces[0].landmarks)
    renderer.draw_emotion_overlay(drawn, result, session_time=1, emotion_duration=1)
    assert not np.array_equal(drawn, image)
