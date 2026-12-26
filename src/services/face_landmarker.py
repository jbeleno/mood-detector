"""Face landmark detection with the MediaPipe Tasks Face Landmarker."""

import time
from pathlib import Path
from typing import Any, List, NamedTuple

import mediapipe as mp
import numpy as np

from config.settings import APP_CONFIG


class DetectedFace(NamedTuple):
    landmarks: List[Any]
    blendshapes: List[Any]


class FaceLandmarkerService:
    """Detects the landmarks of the faces in consecutive video frames."""

    def __init__(self, model_path: Path):
        config = APP_CONFIG["mediapipe"]
        vision = mp.tasks.vision
        options = vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=config.max_num_faces,
            output_face_blendshapes=True,
            min_face_detection_confidence=config.min_detection_confidence,
            min_tracking_confidence=config.min_tracking_confidence,
        )
        self._landmarker = vision.FaceLandmarker.create_from_options(options)
        self._last_timestamp_ms = -1

    def detect(self, image_rgb: np.ndarray) -> List[DetectedFace]:
        """Return the 478 landmarks and the blendshapes of each detected face."""
        # The video mode rejects timestamps that do not strictly increase.
        timestamp_ms = max(int(time.monotonic() * 1000), self._last_timestamp_ms + 1)
        self._last_timestamp_ms = timestamp_ms
        frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        result = self._landmarker.detect_for_video(frame, timestamp_ms)
        return [DetectedFace(*face) for face in zip(result.face_landmarks, result.face_blendshapes, strict=True)]

    def close(self) -> None:
        self._landmarker.close()
