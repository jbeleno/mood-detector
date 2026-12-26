import json
from pathlib import Path

from mood import report

ROOT = Path(__file__).parents[1]


def share(value: float) -> str:
    return f"{value:.0%}".replace("%", " %")


def test_the_readme_says_what_was_measured():
    measures = json.loads((ROOT / "web/src/reading/measures.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    first, now = measures["ways"]["first_version"], measures["ways"]["reader"]
    names = {"happy": "Alegre", "sad": "Triste", "angry": "Enfadada", "neutral": "Neutra"}
    for i, (face, name) in enumerate(names.items()):
        answers = measures["mixed"][i]
        before = measures["first_version_by_face"][face]
        cells = [before, answers[i] / sum(answers), measures["faces"][face]["right"]]
        assert f"| {name} | {' | '.join(map(share, cells))} |" in readme
    assert f"**{share(first['balanced'])}** | **{share(now['balanced'])}**" in readme
    assert f"(entre {now['low'] * 100:.0f} y {now['high'] * 100:.0f})" in readme
    assert f"Medido con {measures['photos']} fotos" in readme
    twice = measures["labels"]["all"]
    assert f"al mirar {twice['photos']} por segunda vez repitió la respuesta en {twice['same']}" in readme
    sure = measures["sure"]
    assert f"el {share(sure['share'])} de las fotos, y ahí acierta el {share(sure['right'])}" in readme
    assert f"solo duda en el {share(measures['unclear']['unsure'])}" in readme


def test_the_evaluation_page_is_the_one_the_measures_write():
    measures = json.loads((ROOT / "web/src/reading/measures.json").read_text(encoding="utf-8"))
    assert (ROOT / "docs/evaluacion.md").read_text(encoding="utf-8") == report.write(measures)
