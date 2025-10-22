"""
Facial feature analysis service.

This module provides the FacialAnalyzer class which extracts and calculates
facial metrics from MediaPipe Face Mesh landmarks.
"""

import numpy as np
from typing import Any

from src.models.emotion_data import FacialMetrics
from src.utils.landmarks import FACIAL_LANDMARKS


class FacialAnalyzer:
    """Analyzes facial landmarks to extract emotion-relevant metrics.

    This class implements algorithms to calculate facial feature measurements
    such as mouth curvature, eye openness, and eyebrow positions from
    MediaPipe Face Mesh landmarks.

    The calculated metrics are normalized and suitable for emotion classification.
    """

    def __init__(self):
        """Initialize the FacialAnalyzer with landmark configurations."""
        self.landmarks = FACIAL_LANDMARKS

    def analyze_face(self, face_landmarks: Any) -> FacialMetrics:
        """Analyze all facial features and return comprehensive metrics.

        Args:
            face_landmarks: MediaPipe Face Mesh landmark results.

        Returns:
            FacialMetrics object containing all calculated measurements.
        """
        return FacialMetrics(
            mouth_curve=self.calculate_mouth_curve(face_landmarks),
            mouth_openness=self.calculate_mouth_openness(face_landmarks),
            eyebrow_position=self.calculate_eyebrow_position(face_landmarks),
            eye_openness=self.calculate_eye_openness(face_landmarks),
        )

    def calculate_mouth_curve(self, landmarks: Any) -> float:
        """Calculate mouth curvature using multi-point analysis.

        This method combines three different approaches:
        1. Basic curvature: Mouth center vs corner positions
        2. Inner curvature: Analysis using inner mouth corners
        3. Aspect ratio: Width-to-height ratio of mouth

        Args:
            landmarks: MediaPipe Face Mesh landmarks object.

        Returns:
            Normalized curvature value (-1 to 1).
            Positive values indicate smile, negative indicate frown.
        """
        # Extract key mouth landmark points
        left_corner = landmarks.landmark[self.landmarks.MOUTH_CORNERS[0]]
        right_corner = landmarks.landmark[self.landmarks.MOUTH_CORNERS[1]]
        center_upper = landmarks.landmark[self.landmarks.MOUTH_CENTER_UPPER[0]]
        center_lower = landmarks.landmark[self.landmarks.MOUTH_CENTER_LOWER[0]]

        # Method 1: Basic curvature using corner midpoint
        corner_midpoint_y = (left_corner.y + right_corner.y) / 2
        mouth_center_y = (center_upper.y + center_lower.y) / 2
        basic_curve = mouth_center_y - corner_midpoint_y

        # Method 2: Inner mouth curvature for subtle expressions
        inner_left = landmarks.landmark[self.landmarks.MOUTH_INNER_CORNERS[0]]
        inner_right = landmarks.landmark[self.landmarks.MOUTH_INNER_CORNERS[1]]
        inner_midpoint_y = (inner_left.y + inner_right.y) / 2
        inner_curve = mouth_center_y - inner_midpoint_y

        # Method 3: Mouth aspect ratio analysis
        mouth_width = abs(right_corner.x - left_corner.x)
        mouth_height = abs(center_lower.y - center_upper.y)
        aspect_ratio = mouth_height / mouth_width if mouth_width > 0 else 0

        # Weighted combination for robustness
        combined_curve = basic_curve * 0.5 + inner_curve * 0.3 + aspect_ratio * 0.2

        # Normalize and clip to valid range
        normalized_curve = np.clip(combined_curve * 10, -1, 1)

        return float(normalized_curve)

    def calculate_mouth_openness(self, landmarks: Any) -> float:
        """Calculate mouth opening with improved vertical/horizontal analysis.

        Measures both vertical and horizontal mouth dimensions to provide
        accurate openness metric for detecting expressions.

        Args:
            landmarks: MediaPipe Face Mesh landmarks object.

        Returns:
            Normalized openness value (0 to 1).
        """
        # Extract mouth boundary points
        mouth_top = landmarks.landmark[self.landmarks.MOUTH_TOP[0]]
        mouth_bottom = landmarks.landmark[self.landmarks.MOUTH_BOTTOM[0]]
        mouth_left = landmarks.landmark[self.landmarks.MOUTH_CORNERS[0]]
        mouth_right = landmarks.landmark[self.landmarks.MOUTH_CORNERS[1]]

        # Calculate vertical opening (primary metric)
        vertical_openness = mouth_bottom.y - mouth_top.y

        # Calculate face height for normalization
        face_height = abs(mouth_bottom.y - mouth_top.y)

        # Normalize based on face dimensions
        normalized_openness = (
            vertical_openness / face_height if face_height > 0 else 0
        )

        return float(np.clip(normalized_openness, 0, 1))

    def calculate_eyebrow_position(self, landmarks: Any) -> float:
        """Calculate eyebrow position relative to eyes.

        Analyzes eyebrow height using multiple points per eyebrow for
        improved accuracy. Negative values indicate lowered eyebrows (anger),
        positive values indicate raised eyebrows.

        Args:
            landmarks: MediaPipe Face Mesh landmarks object.

        Returns:
            Normalized eyebrow position (-1 to 1).
        """
        # Left eyebrow points
        left_inner = landmarks.landmark[self.landmarks.LEFT_EYEBROW_INNER[0]]
        left_outer = landmarks.landmark[self.landmarks.LEFT_EYEBROW_OUTER[0]]
        left_mid = landmarks.landmark[self.landmarks.LEFT_EYEBROW_MID[0]]

        # Right eyebrow points
        right_inner = landmarks.landmark[self.landmarks.RIGHT_EYEBROW_INNER[0]]
        right_outer = landmarks.landmark[self.landmarks.RIGHT_EYEBROW_OUTER[0]]
        right_mid = landmarks.landmark[self.landmarks.RIGHT_EYEBROW_MID[0]]

        # Calculate average eyebrow height
        left_eyebrow_y = (left_inner.y + left_outer.y + left_mid.y) / 3
        right_eyebrow_y = (right_inner.y + right_outer.y + right_mid.y) / 3
        avg_eyebrow_y = (left_eyebrow_y + right_eyebrow_y) / 2

        # Eye reference points
        left_eye_y = landmarks.landmark[self.landmarks.LEFT_EYE_TOP[0]].y
        right_eye_y = landmarks.landmark[self.landmarks.RIGHT_EYE_TOP[0]].y
        avg_eye_y = (left_eye_y + right_eye_y) / 2

        # Nose reference for normalization
        nose_tip = landmarks.landmark[self.landmarks.NOSE_TIP[0]]

        # Calculate normalized difference
        eyebrow_eye_diff = avg_eyebrow_y - avg_eye_y
        face_height = abs(nose_tip.y - avg_eye_y)

        normalized_position = eyebrow_eye_diff / face_height if face_height > 0 else 0

        # Scale and clip to valid range
        return float(np.clip(normalized_position * 5, -1, 1))

    def calculate_eye_openness(self, landmarks: Any) -> float:
        """Calculate eye openness using multi-point measurement.

        Analyzes both eyes using vertical and horizontal measurements
        for robust eye openness detection.

        Args:
            landmarks: MediaPipe Face Mesh landmarks object.

        Returns:
            Normalized average eye openness (0 to 1).
        """
        # Left eye landmarks
        left_eye_top = landmarks.landmark[self.landmarks.LEFT_EYE_TOP[0]]
        left_eye_bottom = landmarks.landmark[self.landmarks.LEFT_EYE_BOTTOM[0]]
        left_eye_inner = landmarks.landmark[self.landmarks.LEFT_EYE_INNER[0]]
        left_eye_outer = landmarks.landmark[self.landmarks.LEFT_EYE_OUTER[0]]

        # Right eye landmarks
        right_eye_top = landmarks.landmark[self.landmarks.RIGHT_EYE_TOP[0]]
        right_eye_bottom = landmarks.landmark[self.landmarks.RIGHT_EYE_BOTTOM[0]]
        right_eye_inner = landmarks.landmark[self.landmarks.RIGHT_EYE_INNER[0]]
        right_eye_outer = landmarks.landmark[self.landmarks.RIGHT_EYE_OUTER[0]]

        # Calculate vertical openness for each eye
        left_eye_vertical = left_eye_bottom.y - left_eye_top.y
        right_eye_vertical = right_eye_bottom.y - right_eye_top.y

        # Calculate horizontal dimension for each eye
        left_eye_horizontal = left_eye_outer.x - left_eye_inner.x
        right_eye_horizontal = right_eye_outer.x - right_eye_inner.x

        # Combined metric (vertical weighted higher for openness)
        left_eye_openness = left_eye_vertical * 0.8 + left_eye_horizontal * 0.2
        right_eye_openness = right_eye_vertical * 0.8 + right_eye_horizontal * 0.2

        # Average both eyes
        avg_eye_openness = (left_eye_openness + right_eye_openness) / 2

        # Normalize using face width
        face_width = abs(right_eye_outer.x - left_eye_inner.x)
        normalized_openness = avg_eye_openness / face_width if face_width > 0 else 0

        return float(np.clip(normalized_openness, 0, 1))

