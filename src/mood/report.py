"""Writes docs/evaluacion.md from the measures, so that no figure is copied by hand."""

from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from mood.reader import FACES

NAMES = {"happy": "Alegre", "sad": "Triste", "angry": "Enfadada", "neutral": "Neutra"}
WAYS = {
    "usual": "Responder siempre lo mismo",
    "first_version": "Las tres reglas de la primera versión",
    "reader": "**Este lector**",
}


def _share(value: float) -> str:
    return f"{value * 100:.0f} %"


def _table(head: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def _mixed(rows: Sequence[Sequence[int]]) -> str:
    return _table(
        ["Parece ↓ / Responde →", *(NAMES[face] for face in FACES)],
        [(NAMES[face], *row) for face, row in zip(FACES, rows, strict=True)],
    )


def _labels(twice: dict[str, dict[str, int]]) -> str:
    def same(name: str) -> str:
        return f"{twice[name]['same']} de {twice[name]['photos']}"

    every = twice["all"]
    return f"""**Esa etiqueta también falla.** El mismo modelo volvió a mirar {every["photos"]} caras al azar,
sin saber qué había dicho, y repitió la respuesta en {every["same"]}: alegres, {same("happy")};
neutras, {same("neutral")}; tristes, {same("sad")}; enfadadas, {same("angry")}. En estas dos
últimas, las cifras de abajo dependen mucho de quién mire."""


def write(m: Mapping[str, Any]) -> str:
    ways = _table(
        ["Forma de responder", "Acierto por cara", "Intervalo del 95 %", "Acierto en el total"],
        [
            (
                WAYS[name],
                _share(w["balanced"]),
                f"{_share(w['low'])} a {_share(w['high'])}",
                _share(w["right"]),
            )
            for name, w in m["ways"].items()
        ],
    )
    before = m["first_version_by_face"]
    faces = _table(
        [
            "La cara parece",
            "Fotos",
            "La reconoce",
            "No lo ve claro",
            "Se equivoca",
            "Reconocía la primera versión",
        ],
        [
            (
                NAMES[face],
                f["photos"],
                _share(f["right"]),
                _share(f["unsure"]),
                _share(f["wrong"]),
                _share(before[face]),
            )
            for face, f in m["faces"].items()
        ],
    )
    sure, unclear, gain = m["sure"], m["unclear"], m["gain"]
    shouting, quiet, talking = (m["mouth"][name] for name in ("angry_open", "angry_closed", "unclear_open"))
    points = " a ".join(f"{gain[key] * 100:+.0f}" for key in ("low", "high"))
    return f"""# Evaluación

La escribe `python -m mood.reproduce`; no se edita a mano.

## Qué se ha medido

{m["photos"]} caras de {m["authors"]} autores, en fotos de Wikimedia Commons con licencia libre. Cada una
la lee un lector que no ha visto ninguna foto de ese autor, ni para aprender ni para elegir su límite
(validación cruzada anidada, en diez partes). El que se publica aprende después con todas.

Aparte hay {unclear["photos"]} caras que al mirarlas no se parecen claramente a ninguna de las cuatro:
alguien que habla, que saca la lengua, que se sorprende. De ellas aprende cuándo tiene que dudar.

La etiqueta dice **qué parece la cara, no qué siente la persona**. La puso un modelo de visión mirando solo
la cara recortada, sin ver la respuesta del programa ni la categoría de la foto, y nadie más la ha revisado.

{_labels(m["labels"])}

Quedaron fuera los menores (y, en la duda, también), quien sale en un mal momento (un duelo, una guerra, un
hospital, la calle) o con poca ropa, los dibujos y las caras tapadas o de perfil. Cada foto está una sola vez,
aunque en Commons haya además un recorte. La [lista](../src/mood/photos.csv) solo tiene fotos en las que el
detector encontró una cara: cuántas se le escapan no está medido.

## Resultado

{ways}

Este lector mejora a las reglas en {gain["value"] * 100:+.0f} puntos [{points}].

«Acierto por cara» es la media de lo que acierta en cada una de las cuatro, para que las más frecuentes no
tapen a las demás. El intervalo sortea autores enteros, porque hay autores con varias fotos. No recoge otra
cosa: las distancias de la cara y la respuesta «no está claro» se añadieron tras comparar variantes con estas
mismas fotos, así que la cifra puede ser algo optimista.

## Lo que se ve en la página

Afirma algo solo cuando lo ve claro. Eso pasa en el {_share(sure["share"])} de esas fotos, y ahí acierta el
{_share(sure["right"])}. Si no, lo dice con un «quizá» y nombra las dos caras entre las que duda. El límite
es el más bajo con el que lo que afirma es verdad 8 de cada 10 veces.

{faces}

De las {unclear["photos"]} caras que no están claras, duda en el {_share(unclear["unsure"])}. En el resto
afirma algo de lo que no hay que fiarse.

**Un enfado con la boca cerrada casi no lo ve.** Reconoce el {_share(shouting["says_angry"])} de las
{shouting["photos"]} caras enfadadas que gritan o enseñan los dientes, y el {_share(quiet["says_angry"])}
de las {quiet["photos"]} que no. Y al revés: del {_share(talking["says_angry"])} de las
{talking["photos"]} caras dudosas con la boca abierta dice que están enfadadas.

## En qué se confunde

Contando también las respuestas con «quizá»:

{_mixed(m["mixed"])}
"""
