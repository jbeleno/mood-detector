"""
UI rendering module.

This module handles all visual rendering for the emotion detection interface,
including overlays and metric displays.
"""

from typing import Any, Tuple

import cv2
import mediapipe as mp
import numpy as np

from config.settings import APP_CONFIG
from src.models.emotion_data import EmotionResult


class UIRenderer:
    """Renders the visual interface for emotion detection.

    Provides methods to draw emotion overlays, confidence bars, metrics,
    and other visual elements on the video feed.

    Attributes:
        emotion_config: Emotion colors and display configuration.
        ui_config: UI layout and sizing configuration.
    """

    def __init__(self):
        """Initialize the UI renderer with configuration."""
        self.emotion_config = APP_CONFIG["emotions"]
        self.ui_config = APP_CONFIG["ui"]
        self.show_metrics = True

    def draw_emotion_overlay(
        self,
        image: np.ndarray,
        result: EmotionResult,
        session_time: int,
        emotion_duration: int,
    ) -> np.ndarray:
        """Draw main emotion detection overlay on image.

        Creates a modern panel with emotion information, confidence bars,
        and animated visual elements.

        Args:
            image: Input image to draw on.
            result: Emotion detection result.
            session_time: Current session time in seconds.
            emotion_duration: Duration of current emotion in frames.

        Returns:
            Image with overlay drawn.
        """
        h, w, c = image.shape
        overlay = image.copy()

        # Panel dimensions and position
        panel_w = self.ui_config.main_panel_width
        panel_h = self.ui_config.main_panel_height
        panel_x, panel_y = 20, 20

        # Draw main panel background
        cv2.rectangle(
            overlay,
            (panel_x, panel_y),
            (panel_x + panel_w, panel_y + panel_h),
            (20, 20, 20),
            -1,
        )

        # Draw colored border based on emotion
        emotion_color = self.emotion_config.colors.get(
            result.emotion, (107, 114, 128)
        )
        cv2.rectangle(
            overlay,
            (panel_x, panel_y),
            (panel_x + panel_w, panel_y + panel_h),
            emotion_color,
            3,
        )

        # Draw title
        self._draw_title(overlay, panel_x, panel_y, panel_w)

        # Draw emotion
        self._draw_emotion(
            overlay, result.emotion, emotion_color, panel_x, panel_y
        )

        # Draw confidence bar
        self._draw_confidence_bar(
            overlay, result.confidence, emotion_color, panel_x, panel_y
        )

        # Draw detailed metrics if enabled
        if self.show_metrics:
            self._draw_metrics(
                overlay, result.metrics.to_dict(), panel_x, panel_y
            )

        # Draw session information
        self._draw_session_info(
            overlay, session_time, emotion_duration, panel_x, panel_y, panel_h
        )

        # Draw circular indicator in corner
        self._draw_indicator(
            overlay, result.emotion, result.confidence, emotion_color, w
        )

        # Apply transparency
        cv2.addWeighted(
            overlay, self.ui_config.overlay_alpha, image, 1 - self.ui_config.overlay_alpha, 0, image
        )

        return image

    def _draw_title(
        self, overlay: np.ndarray, x: int, y: int, width: int
    ) -> None:
        """Draw panel title."""
        title = "ADVANCED MOOD STATE DETECTOR"
        title_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        title_x = x + (width - title_size[0]) // 2
        cv2.putText(
            overlay,
            title,
            (title_x, y + 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )

    def _draw_emotion(
        self,
        overlay: np.ndarray,
        emotion: str,
        color: Tuple[int, int, int],
        x: int,
        y: int,
    ) -> None:
        """Draw emotion name with its colored circle."""
        emoji_x, emoji_y = x + 30, y + 80

        # Draw the colored circle
        cv2.circle(overlay, (emoji_x + 20, emoji_y - 10), 25, color, -1)
        cv2.circle(overlay, (emoji_x + 20, emoji_y - 10), 25, (255, 255, 255), 2)

        # Draw emotion text
        emotion_text = f"{emotion.upper()}"
        cv2.putText(
            overlay,
            emotion_text,
            (emoji_x + 50, emoji_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2,
        )

    def _draw_confidence_bar(
        self,
        overlay: np.ndarray,
        confidence: float,
        color: Tuple[int, int, int],
        x: int,
        y: int,
    ) -> None:
        """Draw confidence bar."""
        bar_x = x + 30
        bar_y = y + 110
        bar_w = self.ui_config.confidence_bar_width
        bar_h = self.ui_config.confidence_bar_height

        # Background
        cv2.rectangle(
            overlay,
            (bar_x, bar_y),
            (bar_x + bar_w, bar_y + bar_h),
            (50, 50, 50),
            -1,
        )

        # Progress bar with gradient
        progress_width = int(bar_w * confidence)
        if progress_width > 0:
            for i in range(progress_width):
                intensity = int(255 * (i / progress_width))
                bar_color = tuple(int(c * intensity / 255) for c in color)
                cv2.rectangle(
                    overlay,
                    (bar_x + i, bar_y),
                    (bar_x + i + 1, bar_y + bar_h),
                    bar_color,
                    -1,
                )

        # Confidence text
        conf_text = f"Confidence: {confidence:.1%}"
        cv2.putText(
            overlay,
            conf_text,
            (bar_x + bar_w + 10, bar_y + 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1,
        )

    def _draw_metrics(
        self, overlay: np.ndarray, metrics: dict, x: int, y: int
    ) -> None:
        """Draw detailed facial metrics."""
        metrics_y = y + 150
        metrics_texts = [
            f"Smile: {metrics['smile']:.3f}",
            f"Mouth frown: {metrics['frown']:.3f}",
            f"Brow down: {metrics['brow_down']:.3f}",
        ]

        for i, text in enumerate(metrics_texts):
            cv2.putText(
                overlay,
                text,
                (x + 30, metrics_y + i * 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (200, 200, 200),
                1,
            )

    def _draw_session_info(
        self,
        overlay: np.ndarray,
        session_time: int,
        duration: int,
        x: int,
        y: int,
        h: int,
    ) -> None:
        """Draw session information."""
        duration_text = f"Duration: {duration} frames"
        time_text = f"Time: {session_time}s"

        cv2.putText(
            overlay,
            duration_text,
            (x + 30, y + h - 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (150, 150, 150),
            1,
        )
        cv2.putText(
            overlay,
            time_text,
            (x + 30, y + h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (150, 150, 150),
            1,
        )

    def _draw_indicator(
        self,
        overlay: np.ndarray,
        emotion: str,
        confidence: float,
        color: Tuple[int, int, int],
        width: int,
    ) -> None:
        """Draw circular emotion indicator in corner."""
        center_x = width - 80
        center_y = 80
        radius = int(30 + confidence * 20)

        # Outer circle
        cv2.circle(overlay, (center_x, center_y), radius + 5, color, 3)

        # Inner filled circle
        cv2.circle(overlay, (center_x, center_y), radius, color, -1)

        self._draw_face(overlay, emotion, (center_x, center_y))

    def _draw_face(self, overlay: np.ndarray, emotion: str, center: Tuple[int, int]) -> None:
        """Draw the emotion as a face made of circles, lines and arcs."""
        x, y = center
        white = (255, 255, 255)
        for side in (-1, 1):
            cv2.circle(overlay, (x + side * 10, y - 6), 3, white, -1, cv2.LINE_AA)

        if emotion == "Happy":
            cv2.ellipse(overlay, (x, y + 5), (13, 10), 0, 0, 180, white, 2, cv2.LINE_AA)
        elif emotion == "Neutral":
            cv2.line(overlay, (x - 12, y + 11), (x + 12, y + 11), white, 2, cv2.LINE_AA)
        else:
            cv2.ellipse(overlay, (x, y + 15), (13, 8), 0, 180, 360, white, 2, cv2.LINE_AA)

        if emotion == "Angry":
            for side in (-1, 1):
                outer, inner = (x + side * 17, y - 17), (x + side * 4, y - 10)
                cv2.line(overlay, outer, inner, white, 2, cv2.LINE_AA)

    def draw_landmarks(
        self, image: np.ndarray, landmarks: Any
    ) -> np.ndarray:
        """Draw important facial landmarks on image.

        Args:
            image: Image to draw on.
            landmarks: MediaPipe landmarks.

        Returns:
            Image with landmarks drawn.
        """
        from src.utils.landmarks import FACIAL_LANDMARKS

        h, w, c = image.shape
        important_points = FACIAL_LANDMARKS.get_important_points()

        for point in important_points:
            x = int(landmarks[point].x * w)
            y = int(landmarks[point].y * h)
            cv2.circle(image, (x, y), 2, (0, 255, 0), -1)

        return image

    def draw_contours(self, image: np.ndarray, landmarks: Any) -> None:
        """Draw the face mesh contours on the image, in place."""
        vision = mp.tasks.vision
        vision.drawing_utils.draw_landmarks(
            image=image,
            landmark_list=landmarks,
            connections=vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS,
            landmark_drawing_spec=None,
            connection_drawing_spec=vision.drawing_styles.get_default_face_mesh_contours_style(),
        )

    def toggle_metrics(self) -> None:
        """Toggle visibility of detailed metrics."""
        self.show_metrics = not self.show_metrics

