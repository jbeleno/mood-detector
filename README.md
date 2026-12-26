# Mood Detector — Real-time emotion detection

[![CI](https://github.com/jbeleno/mood-detector/actions/workflows/ci.yml/badge.svg)](https://github.com/jbeleno/mood-detector/actions/workflows/ci.yml)

Detector de emociones en tiempo real desde la webcam: **MediaPipe Face Landmarker** da 478 puntos y 52 *blendshapes* (puntuaciones de gestos) de la cara, y unas reglas sobre ellos la clasifican como neutral, happy, sad o angry, dibujando el resultado con **OpenCV**. No entrena ningún modelo propio.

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
  → FaceLandmarkerService   478 puntos y 52 blendshapes de una cara
  → FacialAnalyzer          sonrisa, comisuras abajo y cejas abajo (media de ambos lados)
  → EmotionClassifier       promedio de los últimos 10 frames y etiqueta estable
  → UIRenderer / StatisticsDisplay
```

Cada emoción necesita que su gesto llegue a 0,4 (de 0 a 1, en `DetectionThresholds`):

| Emoción | Blendshapes |
|---|---|
| Happy | `mouthSmileLeft` / `mouthSmileRight` |
| Sad | `mouthFrownLeft` / `mouthFrownRight` |
| Angry | `browDownLeft` / `browDownRight`, sin sonrisa (al reír las cejas también bajan) |
| Neutral | ninguno de los anteriores |

La etiqueta solo cambia cuando la nueva se mantiene 5 frames seguidos. Las estadísticas cuentan los frames con rostro de cada emoción.

### Qué tan bien distingue

Probado con 20 fotos de licencia libre, etiquetadas a ojo antes de clasificarlas:

| Expresión | Aciertos |
|---|---|
| Happy | 6 de 6 |
| Neutral | 4 de 4 |
| Sad | 1 de 5 |
| Angry | 1 de 5 |

**Sad y Angry casi no se distinguen:** los fallos salen como Neutral (en una foto de Sad no se detectó la cara). `mouthFrown` y `browDown` se quedan cerca de cero en muchas caras que una persona leería como tristes o enfadadas. Para que se detecten hay que marcar mucho el gesto: comisuras claramente abajo o ceño muy bajo. Es una muestra pequeña, con fotos fijas y varias expresiones actuadas; no es una medida de precisión.

Procesa una sola cara.

## Estructura

```
main.py                        punto de entrada
config/settings.py             cámara, umbrales, interfaz y MediaPipe
src/core/detector.py           bucle principal y teclado
src/services/                  cámara, modelo, landmarks, métricas y clasificador
src/ui/                        panel principal y estadísticas
src/models/emotion_data.py     dataclasses
src/utils/                     índices de landmarks y utilidades
tests/                         reglas, métricas, indicador, descarga del modelo y pipeline con una foto
```

## Tests

```bash
uv run ruff check .
uv run pytest
```

No usan la cámara. El test del pipeline descarga el modelo y una foto de muestra de MediaPipe.

## Licencia

Proyecto personal, disponible para uso educativo y comercial.
