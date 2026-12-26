# Ficha del lector

**Qué es.** 25 gestos de la cara (de 0 a 1) que mide Face Landmarker de MediaPipe, 7 distancias entre sus puntos (entre las cejas, entre los labios, el ancho de la boca…) y un peso para cada uno. Los pesos están en [`reader.json`](../web/src/reading/reader.json) y sus cifras en la [evaluación](evaluacion.md).

## Para qué sirve

Para jugar con la cámara, enseñar cómo lee una máquina un gesto o reaccionar a una sonrisa en algo sin consecuencias.

## Para qué no

- **Para saber qué siente alguien.** Lee la cara, y la cara no lo dice.
- **Para evaluar a personas**: entrevistas, clases, atención al cliente, salud. En la Unión Europea, deducir emociones en el trabajo y en la enseñanza está además [prohibido](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-5) (artículo 5.1.f), salvo por motivos médicos o de seguridad.
- **Con menores.** No se ha medido con ellos.

## Con qué aprendió

Fotos de Wikimedia Commons con licencia libre: [`photos.csv`](../src/mood/photos.csv).

- La etiqueta es la impresión de un modelo de visión, y al mirar otra vez no siempre dijo lo mismo: en las tristes y las enfadadas, poco más de la mitad de las veces. Lo que más mejoraría este lector es que varias personas etiqueten las mismas fotos.
- Muchas caras tristes y enfadadas son actuadas o de momentos extremos: los gestos suaves se le escapan más.
- Todo son fotos sueltas. Con la cámara lee igual, fotograma a fotograma y suavizado, pero cuánto acierta ahí no está medido.
- No se ha medido por edad, tono de piel o sexo: no hay fotos suficientes de cada grupo para decir algo.

## Qué falla más

- **Las caras tristes.** Reconoce una de cada cuatro y confunde cuatro de cada diez, sobre todo con neutras.
- **Los enfados con la boca cerrada.** Casi no los ve: lo que ha aprendido del enfado es sobre todo el grito.
- **Las caras que no son ninguna de las cuatro.** Duda en algo menos de la mitad; en el resto afirma algo que no es. A quien habla, canta o grita de alegría puede verlo enfadado.
- **Las caras neutras.** Solo se atreve a afirmarlo en algo más de una de cada tres; en casi la mitad duda. La primera versión acertaba más en ellas porque respondía «neutra» a seis de cada diez fotos.

Las cifras de cada caso, en la [evaluación](evaluacion.md).
