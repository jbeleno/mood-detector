"""
Facial landmark point definitions for MediaPipe Face Mesh.

This module defines the specific landmark indices used for emotion detection.
MediaPipe Face Mesh provides 468 facial landmark points, and we select the
most relevant ones for detecting emotions.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class FacialLandmarks:
    """MediaPipe Face Mesh landmark indices for emotion detection.

    This class organizes the 468 MediaPipe landmarks into logical groups
    corresponding to facial features important for emotion detection.

    Landmark Groups:
        - Mouth points: Detect smiles, frowns, and mouth movements
        - Eyebrow points: Detect raised/lowered eyebrows (anger, surprise)
        - Eye points: Detect eye openness and narrowing
        - Reference points: For normalization and calibration

    Emotion-Specific Landmarks:

    Happy Detection:
        - Mouth corners (61, 291): Track upward movement
        - Mouth center (13, 14): Measure positive curvature
        - Inner corners (78, 308): Detect smile intensity

    Sad Detection:
        - Mouth corners (61, 291): Track downward movement
        - Mouth center (13, 14): Measure negative curvature
        - Eyebrow points (70, 300): Detect lowering

    Angry Detection:
        - Eyebrow points (70, 63, 300, 293): Track lowering/frowning
        - Eye points: Detect narrowing
        - Mouth points: Detect closure/tension
    """

    # ===== MOUTH LANDMARKS =====
    MOUTH_CORNERS: List[int] = None  # [61, 291]
    MOUTH_CENTER_UPPER: List[int] = None  # [13]
    MOUTH_CENTER_LOWER: List[int] = None  # [14]
    MOUTH_TOP: List[int] = None  # [12]
    MOUTH_BOTTOM: List[int] = None  # [15]
    MOUTH_INNER_CORNERS: List[int] = None  # [78, 308]

    # ===== EYEBROW LANDMARKS =====
    LEFT_EYEBROW_INNER: List[int] = None  # [70]
    LEFT_EYEBROW_OUTER: List[int] = None  # [63]
    LEFT_EYEBROW_MID: List[int] = None  # [105]
    RIGHT_EYEBROW_INNER: List[int] = None  # [300]
    RIGHT_EYEBROW_OUTER: List[int] = None  # [293]
    RIGHT_EYEBROW_MID: List[int] = None  # [334]

    # ===== EYE LANDMARKS =====
    LEFT_EYE_TOP: List[int] = None  # [159]
    LEFT_EYE_BOTTOM: List[int] = None  # [145]
    LEFT_EYE_INNER: List[int] = None  # [133]
    LEFT_EYE_OUTER: List[int] = None  # [33]
    RIGHT_EYE_TOP: List[int] = None  # [386]
    RIGHT_EYE_BOTTOM: List[int] = None  # [374]
    RIGHT_EYE_INNER: List[int] = None  # [362]
    RIGHT_EYE_OUTER: List[int] = None  # [263]

    # ===== REFERENCE LANDMARKS =====
    NOSE_TIP: List[int] = None  # [1]
    NOSE_BRIDGE: List[int] = None  # [6]
    CHIN: List[int] = None  # [175]
    FOREHEAD_CENTER: List[int] = None  # [10]

    def __post_init__(self):
        """Initialize landmark point indices."""
        # Mouth landmarks
        object.__setattr__(self, "MOUTH_CORNERS", [61, 291])
        object.__setattr__(self, "MOUTH_CENTER_UPPER", [13])
        object.__setattr__(self, "MOUTH_CENTER_LOWER", [14])
        object.__setattr__(self, "MOUTH_TOP", [12])
        object.__setattr__(self, "MOUTH_BOTTOM", [15])
        object.__setattr__(self, "MOUTH_INNER_CORNERS", [78, 308])

        # Eyebrow landmarks
        object.__setattr__(self, "LEFT_EYEBROW_INNER", [70])
        object.__setattr__(self, "LEFT_EYEBROW_OUTER", [63])
        object.__setattr__(self, "LEFT_EYEBROW_MID", [105])
        object.__setattr__(self, "RIGHT_EYEBROW_INNER", [300])
        object.__setattr__(self, "RIGHT_EYEBROW_OUTER", [293])
        object.__setattr__(self, "RIGHT_EYEBROW_MID", [334])

        # Eye landmarks
        object.__setattr__(self, "LEFT_EYE_TOP", [159])
        object.__setattr__(self, "LEFT_EYE_BOTTOM", [145])
        object.__setattr__(self, "LEFT_EYE_INNER", [133])
        object.__setattr__(self, "LEFT_EYE_OUTER", [33])
        object.__setattr__(self, "RIGHT_EYE_TOP", [386])
        object.__setattr__(self, "RIGHT_EYE_BOTTOM", [374])
        object.__setattr__(self, "RIGHT_EYE_INNER", [362])
        object.__setattr__(self, "RIGHT_EYE_OUTER", [263])

        # Reference landmarks
        object.__setattr__(self, "NOSE_TIP", [1])
        object.__setattr__(self, "NOSE_BRIDGE", [6])
        object.__setattr__(self, "CHIN", [175])
        object.__setattr__(self, "FOREHEAD_CENTER", [10])

    def get_important_points(self) -> List[int]:
        """Get list of all important landmark points for visualization.

        Returns:
            List of landmark indices used for emotion detection.
        """
        return (
            self.MOUTH_CORNERS
            + self.MOUTH_CENTER_UPPER
            + self.MOUTH_CENTER_LOWER
            + self.LEFT_EYEBROW_INNER
            + self.LEFT_EYEBROW_OUTER
            + self.RIGHT_EYEBROW_INNER
            + self.RIGHT_EYEBROW_OUTER
            + self.LEFT_EYE_TOP
            + self.LEFT_EYE_BOTTOM
            + self.RIGHT_EYE_TOP
            + self.RIGHT_EYE_BOTTOM
        )


# Global instance for easy access
FACIAL_LANDMARKS = FacialLandmarks()

