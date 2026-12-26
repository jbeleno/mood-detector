"""
Camera capture service.

This module handles video capture from the camera using OpenCV.
"""

from typing import Optional, Tuple

import cv2
import numpy as np

from config.settings import APP_CONFIG


class CameraService:
    """Manages video capture from camera.

    Provides a clean interface for initializing and reading frames from
    the camera with proper error handling and resource management.

    Attributes:
        capture: OpenCV VideoCapture object.
        config: Camera configuration parameters.
    """

    def __init__(self):
        """Initialize camera capture with configured parameters."""
        self.config = APP_CONFIG["camera"]
        self.capture: Optional[cv2.VideoCapture] = None
        self._initialize_camera()

    def _initialize_camera(self) -> None:
        """Initialize the camera with configuration settings.

        Raises:
            RuntimeError: If camera cannot be opened.
        """
        self.capture = cv2.VideoCapture(self.config.device_index)

        if not self.capture.isOpened():
            raise RuntimeError(
                f"Failed to open camera at index {self.config.device_index}"
            )

        # Apply camera configuration
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
        self.capture.set(cv2.CAP_PROP_FPS, self.config.fps)

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read a single frame from the camera.

        Returns:
            Tuple of (success, frame):
                - success: True if frame was read successfully.
                - frame: numpy array containing the frame, or None if failed.
        """
        if self.capture is None or not self.capture.isOpened():
            return False, None

        success, frame = self.capture.read()

        if not success:
            return False, None

        # Flip horizontally for mirror effect
        frame = cv2.flip(frame, 1)

        return True, frame

    def is_opened(self) -> bool:
        """Check if camera is currently opened.

        Returns:
            True if camera is opened and ready, False otherwise.
        """
        return self.capture is not None and self.capture.isOpened()

    def release(self) -> None:
        """Release camera resources."""
        if self.capture is not None:
            self.capture.release()
            self.capture = None

    def get_frame_dimensions(self) -> Tuple[int, int]:
        """Get current frame width and height.

        Returns:
            Tuple of (width, height) in pixels.

        Raises:
            RuntimeError: If camera is not initialized.
        """
        if self.capture is None or not self.capture.isOpened():
            raise RuntimeError("Camera is not initialized")

        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

        return width, height

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with automatic cleanup."""
        self.release()

