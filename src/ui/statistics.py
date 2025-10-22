"""
Statistics display module.

This module handles the rendering of session statistics including
emotion distribution charts and confidence graphs.
"""

import cv2
import numpy as np
from collections import deque
from typing import Tuple

from src.models.emotion_data import SessionStatistics
from config.settings import APP_CONFIG


class StatisticsDisplay:
    """Displays session statistics and real-time graphs.

    Renders a statistics panel showing emotion distribution, confidence
    history, and session metrics.

    Attributes:
        emotion_config: Emotion display configuration.
        ui_config: UI layout configuration.
        confidence_history: Recent confidence values for graphing.
        show_graph: Whether to display real-time confidence graph.
    """

    def __init__(self):
        """Initialize statistics display."""
        self.emotion_config = APP_CONFIG["emotions"]
        self.ui_config = APP_CONFIG["ui"]
        self.history_config = APP_CONFIG["history"]

        self.confidence_history: deque = deque(
            maxlen=self.history_config.confidence_history_length
        )
        self.show_graph = True

    def update_confidence_history(self, confidence: float) -> None:
        """Add a new confidence value to history.

        Args:
            confidence: Confidence score to add.
        """
        self.confidence_history.append(confidence)

    def draw_statistics(
        self,
        image: np.ndarray,
        stats: SessionStatistics,
    ) -> np.ndarray:
        """Draw statistics panel on image.

        Args:
            image: Image to draw on.
            stats: Session statistics to display.

        Returns:
            Image with statistics drawn.
        """
        h, w, c = image.shape
        overlay = image.copy()

        # Panel dimensions and position
        panel_w = self.ui_config.stats_panel_width
        panel_h = self.ui_config.stats_panel_height
        panel_x = w - panel_w - 20
        panel_y = h - panel_h - 20

        # Draw panel background
        cv2.rectangle(
            overlay,
            (panel_x, panel_y),
            (panel_x + panel_w, panel_y + panel_h),
            (15, 15, 15),
            -1,
        )

        # Draw border
        cv2.rectangle(
            overlay,
            (panel_x, panel_y),
            (panel_x + panel_w, panel_y + panel_h),
            (100, 100, 100),
            2,
        )

        # Draw title
        cv2.putText(
            overlay,
            "SESSION STATISTICS",
            (panel_x + 20, panel_y + 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )

        # Draw emotion distribution bars
        self._draw_emotion_bars(overlay, stats, panel_x, panel_y)

        # Draw confidence graph if enabled
        if self.show_graph and len(self.confidence_history) > 1:
            self._draw_confidence_graph(overlay, panel_x, panel_y, panel_h)

        # Draw session info
        self._draw_session_info(overlay, stats, panel_x, panel_y, panel_h)

        # Apply transparency
        cv2.addWeighted(
            overlay, self.ui_config.stats_alpha, image, 1 - self.ui_config.stats_alpha, 0, image
        )

        return image

    def _draw_emotion_bars(
        self,
        overlay: np.ndarray,
        stats: SessionStatistics,
        panel_x: int,
        panel_y: int,
    ) -> None:
        """Draw horizontal emotion distribution bars."""
        bar_start_x = panel_x + 20
        bar_start_y = panel_y + 50
        bar_width = 200
        bar_height = 15
        bar_spacing = 25

        total = stats.get_total_detections()
        if total == 0:
            return

        # Get emotions with counts > 0, sorted by frequency
        emotions_to_show = [
            (emotion, count)
            for emotion, count in stats.emotion_counts.items()
            if count > 0
        ]
        emotions_to_show.sort(key=lambda x: x[1], reverse=True)

        for i, (emotion, count) in enumerate(emotions_to_show[:3]):
            percentage = count / total
            emoji = self.emotion_config.emojis.get(emotion, "😐")
            color = self.emotion_config.colors.get(emotion, (128, 128, 128))

            bar_y = bar_start_y + i * bar_spacing

            # Bar background
            cv2.rectangle(
                overlay,
                (bar_start_x, bar_y),
                (bar_start_x + bar_width, bar_y + bar_height),
                (40, 40, 40),
                -1,
            )

            # Progress fill
            progress_width = int(bar_width * percentage)
            if progress_width > 0:
                cv2.rectangle(
                    overlay,
                    (bar_start_x, bar_y),
                    (bar_start_x + progress_width, bar_y + bar_height),
                    color,
                    -1,
                )

            # Label text
            text = f"{emoji} {emotion}: {count} ({percentage:.1%})"
            cv2.putText(
                overlay,
                text,
                (bar_start_x + bar_width + 10, bar_y + 12),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (200, 200, 200),
                1,
            )

    def _draw_confidence_graph(
        self,
        overlay: np.ndarray,
        panel_x: int,
        panel_y: int,
        panel_h: int,
    ) -> None:
        """Draw real-time confidence line graph."""
        graph_x = panel_x + 20
        graph_y = panel_y + panel_h - 60
        graph_width = 200
        graph_height = 40

        # Graph background
        cv2.rectangle(
            overlay,
            (graph_x, graph_y),
            (graph_x + graph_width, graph_y + graph_height),
            (30, 30, 30),
            -1,
        )

        # Draw confidence line
        if len(self.confidence_history) > 1:
            points = []
            for i, conf in enumerate(self.confidence_history):
                x = graph_x + int((i / (len(self.confidence_history) - 1)) * graph_width)
                y = graph_y + graph_height - int(conf * graph_height)
                points.append((x, y))

            # Connect points with lines
            for i in range(len(points) - 1):
                cv2.line(overlay, points[i], points[i + 1], (0, 255, 255), 2)

        # Label
        cv2.putText(
            overlay,
            "Confidence",
            (graph_x, graph_y - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (200, 200, 200),
            1,
        )

    def _draw_session_info(
        self,
        overlay: np.ndarray,
        stats: SessionStatistics,
        panel_x: int,
        panel_y: int,
        panel_h: int,
    ) -> None:
        """Draw session FPS and duration info."""
        fps = stats.get_average_fps()
        fps_text = f"FPS: {fps:.1f}"

        cv2.putText(
            overlay,
            fps_text,
            (panel_x + 20, panel_y + panel_h - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (150, 150, 150),
            1,
        )

    def toggle_graph(self) -> None:
        """Toggle visibility of confidence graph."""
        self.show_graph = not self.show_graph

    def reset(self) -> None:
        """Clear all history data."""
        self.confidence_history.clear()

