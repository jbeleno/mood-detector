# Arquitectura

Dos partes que solo comparten ficheros: `src/mood` aprende y mide con fotos, y `web` es lo que se usa. La página no
necesita Python, ni un servidor.

```mermaid
flowchart LR
    subgraph measure ["src/mood · python -m mood.reproduce"]
        P[photos<br/>lista y descarga] --> F[faces + shape<br/>gestos y distancias]
        F --> C[choose<br/>cuánto frenar, desde cuándo afirmar] --> L[reader<br/>pesos]
        F --> X[exam<br/>autores que no ha visto] --> M[measures] --> R[report]
    end
    L -->|reader.json| W
    M -->|measures.json| T
    subgraph page ["web · en el navegador"]
        S[sources<br/>cámara, foto, ejemplo] --> A[app]
        A --> D[face/finder<br/>MediaPipe] --> W[reading/reader]
        W --> E[reading/steady<br/>solo con cámara] --> V[view/stage]
        T[view/trust]
    end
```

| Parte | Qué decide |
|---|---|
| `src/mood/photos.csv` | Las fotos: autor, licencia, dirección, huella y etiqueta |
| `src/mood/shape.py` y `web/src/face/shape.ts` | Las mismas siete distancias en los dos lados. Un test los compara con una misma cara |
| `src/mood/choose.py` | Cuánto se frenan los pesos y desde cuándo afirma. Solo mira las fotos que le dan |
| `src/mood/exam.py` | Que cada foto la lea alguien que no ha visto nada de su autor, tampoco al elegir |
| `web/src/face` | Encuentra la cara, la endereza y la dibuja |
| `web/src/reading` | De los gestos a la respuesta, y cómo se mantiene quieta con la cámara. Sin nada del navegador |
| `web/src/view` | La pantalla y sus palabras |
| `web/src/app.ts` | Qué se está leyendo, y qué pasa si algo falla |

## Decisiones

- **Una página en vez de una ventana de escritorio.** Se abre sin instalar MediaPipe ni OpenCV, vale para el móvil y
  permite algo que en Python no se puede: impedir que la librería envíe datos.
- **Un peso por gesto, y no algo más grande.** Con estas fotos, un bosque de árboles y una SVM no aciertan más. Y así se
  puede decir por qué ha respondido: los gestos que más han empujado.
- **Aprende también de caras que no son ninguna de las cuatro.** Con las claras acierta lo mismo, y con las que no lo son
  afirma algo menos: en poco más de la mitad, cuando sin ellas lo haría en seis de cada diez. Sigue siendo demasiado.
- **En el procesador y no en la gráfica.** Ahí los gestos salen casi iguales que en Python, que es donde se han medido (solo
  cambia alguna respuesta que estaba en el límite); en la gráfica cambian mucho más. `cases.json` lleva varios casos
  inventados, de nadie, calculados en Python, y un test comprueba que la página da lo mismo.
- **Decir «quizá» cuando no se ve claro.** El límite es el más bajo con el que lo que afirma es verdad 8 de cada 10 veces, y
  se elige sin las fotos con las que se mide.
- **Con la cámara, tiempo y no fotogramas.** Suaviza y espera en milisegundos, así va igual en un móvil lento.
