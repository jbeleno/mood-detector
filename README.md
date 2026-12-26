# Mood Detector

Una página que mira una cara y dice qué parece: alegre, triste, enfadada o neutra. Y cuando no lo ve claro, lo dice. Funciona con tu cámara, con una foto tuya o con los ejemplos que trae, y **la imagen no sale de tu dispositivo**.

![La página: a la izquierda una foto con las líneas de la cara; a la derecha, esas mismas líneas dibujadas y lo que parecen](docs/img/demo.jpg)

## Pruébala

Hace falta Node 24.

```bash
git clone https://github.com/jbeleno/mood-detector.git
cd mood-detector/web
npm ci
npm run demo        # http://localhost:4173
```

Se abre con una foto ya leída y otras seis de ejemplo; en dos de ellas duda. Con la cámara, debajo aparece el último minuto y cuánto ha durado cada cara; la captura solo se guarda si la pides. La página se adapta al móvil, pero los navegadores solo dejan usar la cámara en páginas `https`: hay que publicar la carpeta `web/dist`, que son ficheros sueltos y no necesita servidor propio.

## Cuánto acierta

Medido con 186 fotos libres, cada una leída por un lector que no había visto a ese autor. Qué parece cada cara lo dijo un modelo de visión que solo veía la cara. Nadie más lo ha revisado, y al mirar 71 por segunda vez repitió la respuesta en 51, así que estas cifras son una orientación. Cuántas reconoce:

| | Primera versión | Ahora, contando los «quizá» | Ahora, cuando lo afirma |
| --- | --- | --- | --- |
| Alegre | 74 % | 83 % | 74 % |
| Triste | 9 % | 36 % | 27 % |
| Enfadada | 29 % | 64 % | 55 % |
| Neutra | 87 % | 68 % | 37 % |
| **Media de las cuatro** | **50 %** | **63 %** (entre 56 y 70) | |

Solo afirma algo en el 63 % de las fotos, y ahí acierta el 78 %. En las demás dice «quizá». Eso, con caras que son claramente una de las cuatro. Con las que no, como quien habla o saca la lengua, solo duda en el 47 %: en el resto afirma algo que no es. La página enseña esto mismo debajo de la lectura.

**Lo que peor hace:** las caras tristes, los enfados con la boca cerrada (reconoce 1 de 14) y la gente que habla o canta, que puede parecerle enfadada. La primera versión acertaba más en las neutras porque respondía «neutra» a seis de cada diez fotos.

Detalle, con lo que confunde y de dónde salen las fotos: [evaluación](docs/evaluacion.md). Para qué sirve y para qué no: [ficha del lector](docs/ficha.md).

**Una cara no es una emoción.** Se puede sonreír sin estar alegre y fruncir el ceño para leer mejor. Una [revisión de más de mil trabajos](https://doi.org/10.1177/1529100619832930) concluye que una sonrisa no basta para saber que alguien está contento, ni un ceño para saber que está enfadado. Esto lee gestos.

## Qué pasa con tu imagen

- Todo se calcula en el navegador. No hay servidor que reciba nada.
- La página tiene prohibido conectarse a otro sitio: la regla está en [`index.html`](web/index.html) (`connect-src 'self'`) y la hace cumplir el navegador. MediaPipe, la librería que encuentra la cara, [envía datos de uso a Google](https://developers.google.com/edge/mediapipe/solutions/privacy); aquí no puede.
- La cámara se apaga sola en cuanto la página deja de verse, y no vuelve a encenderse si no se lo pides.
- No guarda fotos, ni vídeo, ni un historial. Al apagar la cámara o cerrar la página no queda nada.

## Trabajar en él

```bash
./check.sh                              # todo lo que tiene que pasar: estilo, tipos, tests y cobertura
uv run python -m mood.reproduce         # baja las fotos, aprende, mide y escribe el lector y el informe
```

Para las dos hace falta [uv](https://docs.astral.sh/uv/getting-started/installation/). Las fotos se bajan de Wikimedia Commons de una en una, unos 15 minutos la primera vez. [Cómo está organizado y por qué](docs/arquitectura.md).

## Licencia

Proyecto personal, disponible para uso educativo y comercial. El modelo que encuentra la cara es [Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) de Google, Apache 2.0. Las fotos de ejemplo llevan su autor y su licencia al pie.
