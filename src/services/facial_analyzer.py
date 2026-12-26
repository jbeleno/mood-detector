"""Turns MediaPipe blendshapes into the metrics used to classify emotions.

Blendshapes are the 52 expression scores (0 to 1) that Face Landmarker returns
with ``output_face_blendshapes=True``.
"""

from typing import Any, Iterable

from src.models.emotion_data import FacialMetrics


class FacialAnalyzer:
    """Extracts the emotion-relevant blendshapes of one face."""

    def analyze_face(self, blendshapes: Iterable[Any]) -> FacialMetrics:
        """Return the metrics of a face.

        Args:
            blendshapes: Categories with ``category_name`` and ``score``.

        Returns:
            FacialMetrics with each left/right pair averaged.
        """
        scores = {shape.category_name: shape.score for shape in blendshapes}

        def both_sides(name: str) -> float:
            return (scores[f"{name}Left"] + scores[f"{name}Right"]) / 2

        return FacialMetrics(
            smile=both_sides("mouthSmile"),
            frown=both_sides("mouthFrown"),
            brow_down=both_sides("browDown"),
        )
