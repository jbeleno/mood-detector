# 🎭 Advanced Mood State Detector

A professional real-time emotion detection system using MediaPipe Face Mesh and OpenCV with a modern, modular architecture.

## ✨ Features

- **3 Emotion Detection**: Happy, Sad, and Angry
- **Real-time Analysis**: 30+ FPS performance with webcam input
- **Modern UI**: Clean, animated interface with confidence visualization
- **Temporal Smoothing**: Stable emotion detection with reduced fluctuations
- **Session Statistics**: Track emotion distribution and session metrics
- **Modular Architecture**: Clean, maintainable code following SOLID principles
- **Type Hints**: Full type annotations for better IDE support and code quality
- **Comprehensive Documentation**: Google-style docstrings throughout

## 🏗️ Project Structure

```
mood_detector_project/
├── main.py                          # Application entry point
├── requirements.txt                 # Project dependencies
├── README.md                        # This file
├── config/
│   ├── __init__.py
│   └── settings.py                  # All configuration and constants
└── src/
    ├── __init__.py
    ├── core/
    │   ├── __init__.py
    │   └── detector.py              # Main MoodDetector orchestrator
    ├── models/
    │   ├── __init__.py
    │   └── emotion_data.py          # Data models (EmotionResult, etc.)
    ├── services/
    │   ├── __init__.py
    │   ├── facial_analyzer.py       # Facial feature analysis
    │   ├── emotion_classifier.py    # Emotion classification logic
    │   └── camera_service.py        # Camera capture management
    ├── ui/
    │   ├── __init__.py
    │   ├── renderer.py              # UI overlay rendering
    │   └── statistics.py            # Statistics display
    └── utils/
        ├── __init__.py
        ├── landmarks.py             # Facial landmark definitions
        └── helpers.py               # Utility functions
```

## 📋 Requirements

- Python 3.8+
- Webcam/Camera
- Operating System: Windows, macOS, or Linux

## 🚀 Installation

1. **Clone or download the project:**
```bash
cd mood_detector_project
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## 💻 Usage

### Running the Application

```bash
python main.py
```

### Keyboard Controls

| Key | Action |
|-----|--------|
| `Q` | Exit application |
| `S` | Save screenshot |
| `R` | Reset session statistics |
| `C` | Show/hide technical metrics |
| `G` | Show/hide real-time graphs |
| `H` | Show help |

## 🎯 Emotion Detection

### Detected Emotions

| Emoji | Emotion | Key Indicators |
|-------|---------|----------------|
| 😊 | **Happy** | Upward mouth curvature, smile |
| 😢 | **Sad** | Downward mouth curve, lowered eyebrows |
| 😠 | **Angry** | Lowered/furrowed eyebrows, closed mouth |

### How It Works

1. **Face Detection**: MediaPipe Face Mesh identifies 468 facial landmarks
2. **Feature Extraction**: Analyzes mouth curvature, eyebrow position, eye openness
3. **Emotion Classification**: Weighted scoring system determines emotion
4. **Temporal Smoothing**: Averages recent detections for stability
5. **Visualization**: Renders emotion with confidence on video feed

## 🏛️ Architecture

### Design Principles

The project follows professional software engineering practices:

- **SOLID Principles**: Each class has a single responsibility
- **Separation of Concerns**: Clear boundaries between modules
- **Dependency Injection**: Services are injected, not created internally
- **Type Safety**: Full type hints throughout the codebase
- **Documentation**: Comprehensive docstrings in Google style

### Key Components

#### Core Layer
- `MoodDetector`: Main orchestrator (Facade pattern)

#### Service Layer
- `FacialAnalyzer`: Extracts metrics from facial landmarks
- `EmotionClassifier`: Classifies emotions from metrics
- `CameraService`: Manages camera capture

#### UI Layer
- `UIRenderer`: Renders main emotion overlay
- `StatisticsDisplay`: Renders statistics panel

#### Data Models
- `EmotionResult`: Emotion detection result
- `FacialMetrics`: Facial feature measurements
- `SessionStatistics`: Session tracking data

## 🔧 Configuration

All configuration is centralized in `config/settings.py`:

```python
# Camera settings
CameraConfig(width=1280, height=720, fps=30)

# Detection thresholds
DetectionThresholds(
    smile_threshold=0.015,
    frown_threshold=-0.012,
    # ...
)

# UI configuration
UIConfig(
    main_panel_width=450,
    overlay_alpha=0.8,
    # ...
)
```

## 📊 Performance

- **FPS**: 30+ frames per second on modern hardware
- **Latency**: < 50ms per frame
- **Accuracy**: Optimized thresholds for reliable detection
- **Memory**: ~ 200MB RAM usage

## 🧪 Code Quality

### Type Checking

```bash
mypy main.py src/
```

### Code Formatting

```bash
black .
```

### Linting

```bash
flake8 src/ config/
```

## 🤝 Contributing

This codebase is designed for easy extension:

1. **Adding New Emotions**: 
   - Update `config/settings.py` emotion configuration
   - Add detection logic in `EmotionClassifier`

2. **Custom Features**:
   - Add new facial metrics in `FacialAnalyzer`
   - Extend UI in `UIRenderer` or `StatisticsDisplay`

3. **Alternative Backends**:
   - Implement new analyzer by extending `FacialAnalyzer`
   - Swap components via dependency injection

## 📝 License

This project is provided as-is for educational and commercial use.

## 🙏 Acknowledgments

- **MediaPipe**: Google's ML framework for face detection
- **OpenCV**: Computer vision library
- **Python Community**: Amazing ecosystem and libraries

## 📧 Support

For issues or questions:
1. Check the documentation in docstrings
2. Review the code comments
3. Examine the example usage in `main.py`

---

**Built with ❤️ using Python, OpenCV, and MediaPipe**
