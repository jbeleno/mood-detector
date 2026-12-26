"""
Utility helper functions.

This module contains general-purpose utility functions used throughout
the application.
"""

from typing import Tuple

import numpy as np


def normalize_value(value: float, min_val: float, max_val: float) -> float:
    """Normalize a value to range [0, 1].

    Args:
        value: Value to normalize.
        min_val: Minimum value of the range.
        max_val: Maximum value of the range.

    Returns:
        Normalized value between 0 and 1.
    """
    if max_val == min_val:
        return 0.0
    return np.clip((value - min_val) / (max_val - min_val), 0.0, 1.0)


def calculate_distance(
    point1: Tuple[float, float], point2: Tuple[float, float]
) -> float:
    """Calculate Euclidean distance between two points.

    Args:
        point1: First point as (x, y) tuple.
        point2: Second point as (x, y) tuple.

    Returns:
        Euclidean distance between the points.
    """
    return np.sqrt((point2[0] - point1[0]) ** 2 + (point2[1] - point1[1]) ** 2)


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between minimum and maximum bounds.

    Args:
        value: Value to clamp.
        min_val: Minimum allowed value.
        max_val: Maximum allowed value.

    Returns:
        Clamped value.
    """
    return max(min_val, min(value, max_val))


def weighted_average(values: np.ndarray, weights: np.ndarray) -> float:
    """Calculate weighted average of values.

    Args:
        values: Array of values.
        weights: Array of weights (must sum to 1).

    Returns:
        Weighted average.

    Raises:
        ValueError: If weights don't sum to approximately 1.
    """
    if not np.isclose(weights.sum(), 1.0):
        raise ValueError(f"Weights must sum to 1.0, got {weights.sum()}")

    return float(np.sum(values * weights))

