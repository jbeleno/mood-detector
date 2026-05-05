# Mood Detector — Real-time emotion detection

[![Python](https://img.shields.io/badge/Python-3.10+-3670A0?style=flat-square&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.10-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10-005CED?style=flat-square)](https://google.github.io/mediapipe/)
[![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?style=flat-square&logo=numpy&logoColor=white)](https://numpy.org/)

Detector de emociones en tiempo real desde webcam usando **MediaPipe Face Mesh** (468 landmarks faciales) + **OpenCV**. Clasifica entre tres estados — happy, sad, angry — combinando métricas geométricas (curvatura de boca, posición de cejas, apertura ocular) con suavizado temporal para reducir jitter.

> Proyecto personal explorando computer vision aplicada. Foco en **arquitectura limpia** (SOLID, separación de capas, dependency injection) tanto como en el modelo en sí — usable como base para extender a más emociones o reemplazar el clasificador.

---

## Highlights

- 👁️ **MediaPipe Face Mesh** — 468 landmarks faciales por frame, sin entrenar nada propio.
- 🧮 **Clasificador heurístico ponderado** sobre métricas geométricas (curvatura de boca, eyebrow raise, mouth open ratio).
- 🎯 **Suavizado temporal** — promedia detecciones recientes para evitar flickering entre estados.
- 🏗️ **Arquitectura por capas**: `core/` (orchestrator), `services/` (analyzer, classifier, camera), `ui/` (renderer, statistics), `models/` (dataclasses), `utils/`.
- ⚙️ **Configuración centralizada** — todos los thresholds y parámetros UI en `config/settings.py` con `@dataclass(frozen=True)`.
- ⚡ **Performance**: 30+ FPS en hardware moderno, ~50ms de latencia, ~200 MB de RAM.
- ⌨️ **Controles**: screenshot, reset stats, métricas técnicas, gráficos, ayuda — todo por hotkey.

## Stack

| Categoría | Tecnología |
|---|---|
| ML / CV | MediaPipe Face Mesh, OpenCV |
| Numérico | NumPy 1.26 |
| Visualización | Matplotlib |
| Lenguaje | Python 3.10+ |

> **NumPy pin:** mantenemos NumPy 1.x porque las wheels actuales de MediaPipe (≤0.10.21) no son compatibles con NumPy 2.x. Subir cuando MediaPipe libere wheels para numpy 2.

---

## Instalación

```bash
git clone https://github.com/jbeleno/mood-detector.git
cd mood-detector

python -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate            # Windows

pip install -r requirements.txt
```

> ⚠️ **No instales `opencv-python` y `opencv-contrib-python` a la vez.** Ambos exportan el mismo módulo y el segundo install silenciosamente shadowa al primero, causando errores raros en runtime.

## Ejecución

```bash
python main.py
```

Necesita una webcam disponible (`device_index=0` por defecto, configurable en `config/settings.py`).

### Atajos de teclado

| Tecla | Acción |
|---|---|
| `Q` | Salir |
| `S` | Guardar screenshot |
| `R` | Reset de estadísticas de sesión |
| `C` | Mostrar/ocultar métricas técnicas |
| `G` | Mostrar/ocultar gráficos en tiempo real |
| `H` | Mostrar ayuda |

---

## Cómo funciona

```
Webcam frame
    ↓
MediaPipe Face Mesh  ──→  468 landmarks (x, y, z normalizados)
    ↓
FacialAnalyzer       ──→  FacialMetrics (mouth_curve, eyebrow_position, eye_open_ratio, ...)
    ↓
EmotionClassifier    ──→  EmotionResult (label, confidence)
                          + temporal smoothing sobre N frames
    ↓
UIRenderer           ──→  Overlay en el frame (estado + confidence + emoji)
    ↓
Display
```

### Pipeline de clasificación

1. **Face detection**: MediaPipe identifica 468 landmarks faciales por frame.
2. **Feature extraction** (`FacialAnalyzer`): calcula métricas geométricas:
   - Curvatura de la boca (smile = positiva, frown = negativa)
   - Posición relativa de las cejas
   - Apertura ocular
   - Apertura de la boca
3. **Emotion classification** (`EmotionClassifier`): scoring ponderado contra los thresholds en `DetectionThresholds`.
4. **Temporal smoothing**: ventana móvil sobre frames recientes — evita que un blink o gesto fugaz cambie el estado mostrado.
5. **Visualization** (`UIRenderer`): overlay con estado actual, confianza y emoji sobre el feed.

### Emociones soportadas

| Emoji | Emoción | Métricas dominantes |
|---|---|---|
| 😊 | Happy | Curvatura de boca positiva (smile) |
| 😢 | Sad | Curvatura de boca negativa + cejas bajas |
| 😠 | Angry | Cejas fruncidas/bajas + boca cerrada |

---

## Arquitectura

```
mood-detector/
├── main.py                    # Entry point
├── config/
│   └── settings.py            # Dataclasses con TODA la config
└── src/
    ├── core/
    │   └── detector.py        # MoodDetector — orquesta el ciclo de captura
    ├── services/
    │   ├── camera_service.py  # OpenCV VideoCapture wrapper
    │   ├── facial_analyzer.py # Landmarks → FacialMetrics
    │   └── emotion_classifier.py  # FacialMetrics → EmotionResult
    ├── ui/
    │   ├── renderer.py        # Overlay principal
    │   └── statistics.py      # Panel de stats de sesión
    ├── models/
    │   └── emotion_data.py    # EmotionResult, FacialMetrics, SessionStatistics
    └── utils/
        ├── landmarks.py       # Constantes de landmarks (índices MediaPipe)
        └── helpers.py
```

### Decisiones de diseño

- **Single Responsibility por clase** — `FacialAnalyzer` no clasifica, `EmotionClassifier` no lee landmarks, `CameraService` no analiza.
- **Dependency injection** — el `MoodDetector` recibe servicios construidos, no los instancia. Permite reemplazar `FacialAnalyzer` por otro backend (DeepFace, FER, etc.) sin tocar el orquestador.
- **Configuración inmutable** — `@dataclass(frozen=True)` previene mutaciones accidentales en runtime.
- **Type hints** en todas las firmas públicas (compatible con `mypy --strict`).

## Configuración

Todos los parámetros vivien en `config/settings.py`:

```python
@dataclass(frozen=True)
class CameraConfig:
    width: int = 1280
    height: int = 720
    fps: int = 30
    device_index: int = 0

@dataclass(frozen=True)
class DetectionThresholds:
    smile_threshold: float = 0.015
    frown_threshold: float = -0.012
    mouth_open_threshold: float = 0.025
    eyebrow_raise_threshold: float = 0.008
    min_confidence_score: float = 0.3
```

Para calibrar, ajustar y volver a correr — sin tocar lógica.

---

## Performance observado

- **FPS**: 30+ en hardware moderno (Apple Silicon, Ryzen 5+ con webcam 720p).
- **Latencia**: < 50 ms por frame (extracción de landmarks + clasificación).
- **RAM**: ~200 MB — MediaPipe Face Mesh es relativamente liviano.

> ⚠️ **Para máquinas modestas** (RAM ≤ 8 GB con muchos procesos abiertos): bajar `CameraConfig.width/height` a 640×480 y `fps=15` reduce el footprint significativamente sin afectar la detección.

## Calidad de código

```bash
# Type checking
mypy main.py src/ config/

# Formatting
black .

# Linting
flake8 src/ config/
```

---

## Mejoras pendientes (deuda técnica reconocida)

- **Tests unitarios**: actualmente no hay suite. Cubrir al menos `EmotionClassifier` con FacialMetrics sintéticas y `FacialAnalyzer` con landmarks fijos.
- **Más emociones**: surprised, disgusted, fearful, neutral. Requiere más métricas (apertura de ojos, asimetrías).
- **Calibración por usuario**: thresholds fijos asumen rostro "promedio"; un baseline de 5 segundos por usuario daría mejor precisión.
- **Reemplazar el clasificador heurístico** por un modelo entrenado (FER+ dataset, fine-tuning sobre embeddings de Face Mesh).
- **Soporte multi-cara**: hoy procesa solo el primer rostro detectado.
- **Tracking de identidad** entre frames (re-id) para stats por persona en sesiones grupales.
- **Privacy mode**: opción de procesar todo localmente sin escribir frames a disco (ya es el caso, pero documentar explícitamente).
- **Migrar a NumPy 2.x** cuando MediaPipe libere wheels compatibles.

---

## Licencia

Proyecto personal, disponible para uso educativo y comercial.

## Reconocimientos

- **MediaPipe** (Google) — framework de ML para detección facial.
- **OpenCV** — librería de visión por computador que mueve casi todo lo serio en CV.
