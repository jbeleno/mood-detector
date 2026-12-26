"""
Main emotion detection module.

This module contains the MoodDetector class which orchestrates all components
of the emotion detection system.
"""

import time

import cv2
import numpy as np

from config.settings import APP_CONFIG
from src.models.emotion_data import SessionStatistics
from src.services import (
    CameraService,
    EmotionClassifier,
    FaceLandmarkerService,
    FacialAnalyzer,
    ensure_model,
)
from src.ui import StatisticsDisplay, UIRenderer


class MoodDetector:
    """Advanced real-time emotion detection system.

    Orchestrates all components including facial analysis, emotion classification,
    camera capture, and UI rendering to provide a complete emotion detection
    application.

    This class follows the Facade pattern, providing a simple interface to
    a complex subsystem of services and components.

    Attributes:
        facial_analyzer: Analyzes facial features from landmarks.
        emotion_classifier: Classifies emotions from facial metrics.
        camera: Manages camera capture.
        ui_renderer: Renders the main UI overlay.
        stats_display: Renders statistics panel.
        face_landmarker: MediaPipe Face Landmarker detector.
        statistics: Session statistics tracker.
    """

    def __init__(self):
        """Initialize the Mood Detector with all required components."""
        # The model is resolved first so a download error never leaves the camera open
        model_path = ensure_model()

        # Initialize services
        self.facial_analyzer = FacialAnalyzer()
        self.emotion_classifier = EmotionClassifier()
        self.face_landmarker = FaceLandmarkerService(model_path)
        self.camera = CameraService()
        self.ui_renderer = UIRenderer()
        self.stats_display = StatisticsDisplay()

        # Session tracking
        self.statistics = SessionStatistics()
        self.current_emotion = None
        self.emotion_duration = 0

    def run(self) -> None:
        """Run the main emotion detection loop.

        Displays welcome message, processes video frames in real-time,
        detects emotions, renders UI, and handles user input.
        """
        self._display_welcome_message()

        frame_count = 0
        fps_start_time = time.time()

        try:
            while self.camera.is_opened():
                success, image = self.camera.read_frame()

                if not success:
                    print("❌ Error: Failed to read camera")
                    break

                frame_count += 1
                self.statistics.total_frames = frame_count
                h, w, c = image.shape

                # Detect face landmarks
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                faces = self.face_landmarker.detect(image_rgb)

                # Process detections
                if faces:
                    for face_landmarks, blendshapes in faces:
                        # Analyze facial features
                        metrics = self.facial_analyzer.analyze_face(blendshapes)

                        # Classify emotion
                        emotion_result = self.emotion_classifier.classify_emotion(
                            metrics
                        )

                        # Update statistics
                        self._update_emotion_tracking(emotion_result.emotion)
                        self.stats_display.update_confidence_history(
                            emotion_result.confidence
                        )

                        # Draw landmarks if enabled
                        if self.ui_renderer.show_metrics:
                            image = self.ui_renderer.draw_landmarks(
                                image, face_landmarks
                            )

                        # Draw main UI overlay
                        session_time = int(self.statistics.get_session_duration())
                        image = self.ui_renderer.draw_emotion_overlay(
                            image,
                            emotion_result,
                            session_time,
                            self.emotion_duration,
                        )

                        # Draw facial mesh contours
                        self.ui_renderer.draw_contours(image, face_landmarks)
                else:
                    # No face detected
                    self.emotion_classifier.reset_history()
                    cv2.putText(
                        image,
                        "No face detected",
                        (w // 2 - 100, h // 2),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        2,
                    )
                    cv2.putText(
                        image,
                        "Make sure you are facing the camera",
                        (w // 2 - 150, h // 2 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 255),
                        2,
                    )

                # Draw statistics panel
                image = self.stats_display.draw_statistics(image, self.statistics)

                # Display FPS
                if frame_count % 30 == 0:
                    fps = 30 / (time.time() - fps_start_time)
                    fps_start_time = time.time()
                    cv2.putText(
                        image,
                        f"FPS: {fps:.1f}",
                        (10, h - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        1,
                    )

                # Show image
                cv2.imshow("🎭 Advanced Mood State Detector", image)

                # Handle keyboard input
                if not self._handle_input(cv2.waitKey(1) & 0xFF, image):
                    break

        finally:
            self._cleanup()
            self._display_final_statistics()

    def _update_emotion_tracking(self, emotion: str) -> None:
        """Count this frame and how long the current emotion has lasted.

        Args:
            emotion: Current detected emotion.
        """
        self.statistics.increment_emotion(emotion)
        if emotion != self.current_emotion:
            self.current_emotion = emotion
            self.emotion_duration = 0
        else:
            self.emotion_duration += 1

    def _handle_input(self, key: int, image: np.ndarray) -> bool:
        """Handle keyboard input.

        Args:
            key: Key code from cv2.waitKey().
            image: Current frame for screenshot functionality.

        Returns:
            True to continue, False to exit.
        """
        if key == ord("q"):
            print("\n👋 Closing application...")
            return False

        elif key == ord("s"):
            filename = f"mood_capture_{int(time.time())}.jpg"
            cv2.imwrite(filename, image)
            print(f"📸 Screenshot saved as: {filename}")

        elif key == ord("r"):
            self.statistics.reset()
            self.stats_display.reset()
            self.emotion_classifier.reset_history()
            print("🔄 Statistics reset")

        elif key == ord("c"):
            self.ui_renderer.toggle_metrics()
            print(
                f"📊 Technical metrics {'shown' if self.ui_renderer.show_metrics else 'hidden'}"
            )

        elif key == ord("g"):
            self.stats_display.toggle_graph()
            print(
                f"📈 Real-time graphs {'shown' if self.stats_display.show_graph else 'hidden'}"
            )

        elif key == ord("h"):
            self._show_help()

        return True

    def _display_welcome_message(self) -> None:
        """Display welcome message and instructions."""
        print("=" * 60)
        print("🎭 ADVANCED MOOD STATE DETECTOR 🎭")
        print("=" * 60)
        print("\n📊 DETECTED EMOTIONS:")
        print("  😐 Neutral - No expression above its threshold")
        print("  😊 Happy   - Smile")
        print("  😢 Sad     - Mouth corners pulled down")
        print("  😠 Angry   - Lowered eyebrows")

        print("\n🎮 INTERACTIVE CONTROLS:")
        print("  'q' - Exit application")
        print("  's' - Save screenshot")
        print("  'r' - Reset session statistics")
        print("  'c' - Show/hide technical metrics")
        print("  'g' - Show/hide real-time graphs")
        print("  'h' - Show/hide help")

        print("\n💡 ADVANCED FEATURES:")
        print("  • MediaPipe blendshapes")
        print("  • Temporal smoothing of the detected emotion")
        print("  • Modern visual interface with animations")
        print("  • Real-time statistics with graphs")

        print("\n🚀 Starting application...")
        print("=" * 60)

    def _show_help(self) -> None:
        """Display help information."""
        print("\n" + "=" * 60)
        print("HELP - KEYBOARD CONTROLS")
        print("=" * 60)
        print("Q - Exit application")
        print("S - Save screenshot")
        print("R - Reset statistics")
        print("C - Show/hide metrics")
        print("G - Show/hide graphs")
        print("H - Show help")
        print("=" * 60 + "\n")

    def _cleanup(self) -> None:
        """Release all resources."""
        print("🧹 Releasing resources...")
        self.camera.release()
        cv2.destroyAllWindows()
        self.face_landmarker.close()
        print("✅ Resources released successfully")

    def _display_final_statistics(self) -> None:
        """Display final session statistics."""
        emotion_config = APP_CONFIG["emotions"]

        print("\n" + "=" * 60)
        print("📊 FINAL SESSION STATISTICS")
        print("=" * 60)

        duration = self.statistics.get_session_duration()
        total = self.statistics.get_total_detections()

        print(f"⏱️  Total session time: {int(duration)} seconds")
        print(f"📈 Total detections: {total}")
        print(f"🎯 Average FPS: {self.statistics.get_average_fps():.1f}")

        print("\n📊 EMOTION DISTRIBUTION:")
        if total > 0:
            for emotion, count in sorted(
                self.statistics.emotion_counts.items(),
                key=lambda x: x[1],
                reverse=True,
            ):
                if count > 0:
                    percentage = self.statistics.get_emotion_percentage(emotion)
                    emoji = emotion_config.emojis.get(emotion, "😐")
                    bar_length = int(percentage / 2)
                    bar = "█" * bar_length + "░" * (50 - bar_length)
                    print(
                        f"  {emoji} {emotion:12} {count:6} frames ({percentage:5.1f}%) {bar}"
                    )

        print("\n🎉 Thank you for using the Advanced Mood State Detector!")
        print("=" * 60)

