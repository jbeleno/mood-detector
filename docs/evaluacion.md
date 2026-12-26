# Evaluación

La escribe `python -m mood.reproduce`; no se edita a mano.

## Qué se ha medido

186 caras de 167 autores, en fotos de Wikimedia Commons con licencia libre. Cada una
la lee un lector que no ha visto ninguna foto de ese autor, ni para aprender ni para elegir su límite
(validación cruzada anidada, en diez partes). El que se publica aprende después con todas.

Aparte hay 128 caras que al mirarlas no se parecen claramente a ninguna de las cuatro:
alguien que habla, que saca la lengua, que se sorprende. De ellas aprende cuándo tiene que dudar.

La etiqueta dice **qué parece la cara, no qué siente la persona**. La puso un modelo de visión mirando solo
la cara recortada, sin ver la respuesta del programa ni la categoría de la foto, y nadie más la ha revisado.

**Esa etiqueta también falla.** El mismo modelo volvió a mirar 71 caras al azar,
sin saber qué había dicho, y repitió la respuesta en 51: alegres, 11 de 13;
neutras, 15 de 17; tristes, 3 de 5; enfadadas, 3 de 6. En estas dos
últimas, las cifras de abajo dependen mucho de quién mire.

Quedaron fuera los menores (y, en la duda, también), quien sale en un mal momento (un duelo, una guerra, un
hospital, la calle) o con poca ropa, los dibujos y las caras tapadas o de perfil. Cada foto está una sola vez,
aunque en Commons haya además un recorte. La [lista](../src/mood/photos.csv) solo tiene fotos en las que el
detector encontró una cara: cuántas se le escapan no está medido.

## Resultado

| Forma de responder | Acierto por cara | Intervalo del 95 % | Acierto en el total |
| --- | --- | --- | --- |
| Responder siempre lo mismo | 25 % | 25 % a 25 % | 40 % |
| Las tres reglas de la primera versión | 50 % | 44 % a 55 % | 61 % |
| **Este lector** | 63 % | 56 % a 70 % | 67 % |

Este lector mejora a las reglas en +13 puntos [+6 a +21].

«Acierto por cara» es la media de lo que acierta en cada una de las cuatro, para que las más frecuentes no
tapen a las demás. El intervalo sortea autores enteros, porque hay autores con varias fotos. No recoge otra
cosa: las distancias de la cara y la respuesta «no está claro» se añadieron tras comparar variantes con estas
mismas fotos, así que la cifra puede ser algo optimista.

## Lo que se ve en la página

Afirma algo solo cuando lo ve claro. Eso pasa en el 63 % de esas fotos, y ahí acierta el
78 %. Si no, lo dice con un «quizá» y nombra las dos caras entre las que duda. El límite
es el más bajo con el que lo que afirma es verdad 8 de cada 10 veces.

| La cara parece | Fotos | La reconoce | No lo ve claro | Se equivoca | Reconocía la primera versión |
| --- | --- | --- | --- | --- | --- |
| Alegre | 47 | 74 % | 19 % | 6 % | 74 % |
| Triste | 22 | 27 % | 32 % | 41 % | 9 % |
| Enfadada | 42 | 55 % | 38 % | 7 % | 29 % |
| Neutra | 75 | 37 % | 48 % | 15 % | 87 % |

De las 128 caras que no están claras, duda en el 47 %. En el resto
afirma algo de lo que no hay que fiarse.

**Un enfado con la boca cerrada casi no lo ve.** Reconoce el 79 % de las
28 caras enfadadas que gritan o enseñan los dientes, y el 7 %
de las 14 que no. Y al revés: del 59 % de las
41 caras dudosas con la boca abierta dice que están enfadadas.

## En qué se confunde

Contando también las respuestas con «quizá»:

| Parece ↓ / Responde → | Alegre | Triste | Enfadada | Neutra |
| --- | --- | --- | --- | --- |
| Alegre | 39 | 5 | 1 | 2 |
| Triste | 3 | 8 | 3 | 8 |
| Enfadada | 2 | 4 | 27 | 9 |
| Neutra | 4 | 15 | 5 | 51 |
