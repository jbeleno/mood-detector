# Mood Detector — Real-time emotion detection

[![CI](https://github.com/jbeleno/mood-detector/actions/workflows/ci.yml/badge.svg)](https://github.com/jbeleno/mood-detector/actions/workflows/ci.yml)

Detector de emociones en tiempo real desde la webcam: **MediaPipe Face Landmarker** extrae 478 puntos de la cara y unas reglas sobre su geometría la clasifican como happy, sad o angry, dibujando el resultado con **OpenCV**. No entrena ningún modelo propio.

## Instalación

Requisitos: [uv](https://docs.astral.sh/uv/) (instala Python 3.12 o superior si no lo tienes), una webcam y conexión a internet la primera vez. En Linux, además: `sudo apt-get install libgl1 libegl1 libgles2 libportaudio2`.

```bash
git clone https://github.com/jbeleno/mood-detector.git
cd mood-detector
uv sync
uv run pytest      # comprueba la instalación sin encender la cámara
uv run python main.py
```

El modelo (`face_landmarker.task`, 3,6 MB) se descarga solo desde el almacenamiento de Google la primera vez, se guarda en `models/` y se verifica con SHA-256.

### Controles

Con la ventana del video enfocada:

| Tecla | Acción |
|---|---|
| `Q` | Salir |
| `S` | Guardar captura (`mood_capture_<timestamp>.jpg`) |
| `R` | Reiniciar las estadísticas de la sesión |
| `C` | Mostrar u ocultar las métricas y los puntos de referencia |
| `G` | Mostrar u ocultar la gráfica de confianza |
| `H` | Imprimir la ayuda en la terminal |

### Problemas típicos

- **`Failed to open camera at index 0`**: en macOS, da permiso de cámara a la terminal (Ajustes del Sistema → Privacidad y seguridad → Cámara). Si hay varias cámaras, cambia `device_index` en `config/settings.py`.
- **`Could not download the face model`**: descarga a mano el archivo de la URL que muestra el error y guárdalo como `models/face_landmarker.task`.
- **`libGL.so.1`, `libGLESv2.so.2` o `PortAudio library not found` en Linux**: faltan las librerías del sistema indicadas en los requisitos.

## Privacidad

El video se procesa en tu equipo y solo se escribe a disco si pulsas `S`. MediaPipe Tasks sí envía a Google métricas de uso y rendimiento de la librería (no las imágenes) y no ofrece una opción para desactivarlo: ver el [aviso de privacidad](https://developers.google.com/edge/mediapipe/solutions/privacy).

## Cómo funciona

```
Frame de la webcam (en espejo)
  → FaceLandmarkerService   478 puntos normalizados de una cara
  → FacialAnalyzer          curvatura y apertura de boca, posición de cejas, apertura de ojos
  → EmotionClassifier       puntuación por emoción + suavizado de la confianza
  → UIRenderer / StatisticsDisplay
```

Las reglas, con los umbrales de `DetectionThresholds`:

| Emoción | Regla |
|---|---|
| Happy | Curvatura de boca por encima de `smile_threshold` |
| Sad | Curvatura de boca por debajo de `frown_threshold` |
| Angry | Posición de cejas por debajo de `-eyebrow_raise_threshold` |

### Limitaciones conocidas

- La posición de las cejas sale siempre negativa (las cejas están encima de los ojos), así que una cara neutra se clasifica como **Angry**.
- La métrica de apertura de boca vale siempre 1.0: se normaliza contra sí misma.
- Las estadísticas de sesión cuentan cambios de emoción, no frames, y la emoción inicial (Happy) no se cuenta hasta que cambia.
- El suavizado temporal ajusta la confianza mostrada, no la etiqueta.
- Procesa una sola cara. OpenCV no dibuja emojis: en el indicador de la esquina aparece `?`.

## Estructura

```
main.py                        punto de entrada
config/settings.py             cámara, umbrales, interfaz y MediaPipe
src/core/detector.py           bucle principal y teclado
src/services/                  cámara, modelo, landmarks, métricas y clasificador
src/ui/                        panel principal y estadísticas
src/models/emotion_data.py     dataclasses
src/utils/                     índices de landmarks y utilidades
tests/                         reglas, métricas, descarga del modelo y pipeline con una foto de muestra
```

## Tests

```bash
uv run ruff check .
uv run pytest
```

No usan la cámara. El test del pipeline descarga el modelo y una foto de muestra de MediaPipe.

## Licencia

Proyecto personal, disponible para uso educativo y comercial.
