# 📁 Estructura del Proyecto - Mood Detector

## 🗂️ Organización de Carpetas

```
mood-detector/
│
├── 📄 main.py                       # Punto de entrada de la aplicación
├── 📄 requirements.txt              # Dependencias del proyecto
├── 📄 README.md                     # Documentación principal
├── 📄 REFACTORING_GUIDE.md         # Guía de refactorización
├── 📄 ESTRUCTURA.md                # Este archivo
├── 📄 .gitignore                   # Archivos ignorados por Git
│
├── 📁 config/                      # ⚙️ CONFIGURACIÓN
│   ├── __init__.py
│   └── settings.py                 # Todos los parámetros centralizados
│       ├── CameraConfig            # Configuración de cámara
│       ├── DetectionThresholds     # Umbrales de detección
│       ├── EmotionConfig           # Colores y emojis
│       ├── UIConfig                # Configuración de interfaz
│       ├── MediaPipeConfig         # Configuración de MediaPipe
│       └── HistoryConfig           # Configuración de historial
│
└── 📁 src/                         # 💻 CÓDIGO FUENTE
    ├── __init__.py
    │
    ├── 📁 core/                    # 🎯 NÚCLEO
    │   ├── __init__.py
    │   └── detector.py             # MoodDetector (Orquestador principal)
    │
    ├── 📁 models/                  # 📊 MODELOS DE DATOS
    │   ├── __init__.py
    │   └── emotion_data.py
    │       ├── FacialMetrics       # Métricas faciales
    │       ├── EmotionResult       # Resultado de detección
    │       └── SessionStatistics   # Estadísticas de sesión
    │
    ├── 📁 services/                # 🔧 SERVICIOS
    │   ├── __init__.py
    │   ├── facial_analyzer.py      # FacialAnalyzer
    │   │   ├── calculate_mouth_curve()
    │   │   ├── calculate_mouth_openness()
    │   │   ├── calculate_eyebrow_position()
    │   │   └── calculate_eye_openness()
    │   │
    │   ├── emotion_classifier.py   # EmotionClassifier
    │   │   ├── classify_emotion()
    │   │   ├── _calculate_emotion_scores()
    │   │   └── _apply_temporal_smoothing()
    │   │
    │   └── camera_service.py       # CameraService
    │       ├── read_frame()
    │       ├── is_opened()
    │       └── release()
    │
    ├── 📁 ui/                      # 🎨 INTERFAZ DE USUARIO
    │   ├── __init__.py
    │   ├── renderer.py             # UIRenderer
    │   │   ├── draw_emotion_overlay()
    │   │   ├── draw_landmarks()
    │   │   └── toggle_metrics()
    │   │
    │   └── statistics.py           # StatisticsDisplay
    │       ├── draw_statistics()
    │       ├── update_confidence_history()
    │       └── toggle_graph()
    │
    └── 📁 utils/                   # 🛠️ UTILIDADES
        ├── __init__.py
        ├── landmarks.py            # FacialLandmarks
        │   └── Definiciones de 468 puntos faciales
        │
        └── helpers.py              # Funciones auxiliares
            ├── normalize_value()
            ├── calculate_distance()
            ├── clamp()
            └── weighted_average()
```

## 🚀 Cómo Ejecutar

### 1. Navegar a la carpeta del proyecto
```bash
cd mood-detector
```

### 2. Crear entorno virtual (recomendado)
```bash
python -m venv venv

# Activar en Windows:
venv\Scripts\activate

# Activar en Linux/Mac:
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación
```bash
python main.py
```

## 📋 Archivos Principales

| Archivo | Descripción |
|---------|-------------|
| `main.py` | Punto de entrada, inicializa y ejecuta el detector |
| `requirements.txt` | Lista de dependencias necesarias |
| `README.md` | Documentación completa del proyecto |
| `REFACTORING_GUIDE.md` | Guía detallada de la refactorización |
| `.gitignore` | Archivos que Git debe ignorar |

## 🎯 Módulos Principales

### Core (`src/core/`)
- **detector.py**: Orquesta todos los componentes del sistema

### Models (`src/models/`)
- **emotion_data.py**: Estructuras de datos para emociones y métricas

### Services (`src/services/`)
- **facial_analyzer.py**: Analiza características faciales
- **emotion_classifier.py**: Clasifica emociones
- **camera_service.py**: Gestiona la cámara

### UI (`src/ui/`)
- **renderer.py**: Renderiza la interfaz principal
- **statistics.py**: Muestra estadísticas en tiempo real

### Utils (`src/utils/`)
- **landmarks.py**: Definiciones de puntos faciales MediaPipe
- **helpers.py**: Funciones de utilidad general

## 🔧 Personalización

### Cambiar Umbrales de Detección
Editar `config/settings.py`:
```python
@dataclass(frozen=True)
class DetectionThresholds:
    smile_threshold: float = 0.015      # Ajustar aquí
    frown_threshold: float = -0.012     # Ajustar aquí
    # ...
```

### Modificar Colores de Emociones
Editar `config/settings.py`:
```python
colors: Dict[str, Tuple[int, int, int]] = {
    "Happy": (34, 197, 94),   # Verde
    "Sad": (59, 130, 246),    # Azul
    "Angry": (239, 68, 68),   # Rojo
}
```

### Agregar Nueva Emoción
1. Actualizar `config/settings.py` con nuevo color y emoji
2. Modificar `src/services/emotion_classifier.py` con lógica de detección
3. Actualizar `src/models/emotion_data.py` si es necesario

## 📚 Documentación

Cada módulo incluye:
- ✅ Docstrings estilo Google
- ✅ Type hints completos
- ✅ Comentarios explicativos
- ✅ Ejemplos de uso

## 🎓 Principios Aplicados

- **SOLID**: Single Responsibility, Open/Closed, etc.
- **Clean Code**: Nombres descriptivos, funciones pequeñas
- **Type Safety**: Type hints en todo el código
- **DRY**: Don't Repeat Yourself
- **Separation of Concerns**: Responsabilidades bien definidas

## 📞 Comandos Útiles

```bash
# Ejecutar aplicación
python main.py

# Instalar dependencias
pip install -r requirements.txt

# Crear entorno virtual
python -m venv venv

# Activar entorno (Windows)
venv\Scripts\activate

# Activar entorno (Linux/Mac)
source venv/bin/activate
```

## 🎨 Controles de Teclado

| Tecla | Acción |
|-------|--------|
| `Q` | Salir de la aplicación |
| `S` | Guardar captura de pantalla |
| `R` | Reiniciar estadísticas |
| `C` | Mostrar/ocultar métricas técnicas |
| `G` | Mostrar/ocultar gráficos |
| `H` | Mostrar ayuda |

---

**¡Todo organizado y listo para usar!** 🎉

