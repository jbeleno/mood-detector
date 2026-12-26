import json
from dataclasses import replace

from conftest import photo

from mood import reproduce


def test_one_command_learns_measures_and_writes_everything(toy_photos, tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    assert reproduce.main(["--data", str(tmp_path), "--out", str(out)]) == 0

    assert f"no face found: {toy_photos[0].page}" in capsys.readouterr().out
    page = out / "web" / "src" / "reading"
    reader, measures = (json.loads((page / f"{name}.json").read_text()) for name in ("reader", "measures"))
    assert reader["gestures"] == ["browDown", "browInnerUp", "lipsApart", "mouthFrown", "mouthSmile"]
    assert measures["photos"] == 159
    assert measures["unclear"]["photos"] == 40
    assert measures["labels"]["all"] == {"photos": 49, "same": 49}
    assert measures["ways"]["reader"]["balanced"] > measures["ways"]["first_version"]["balanced"]
    assert measures["ways"]["usual"]["balanced"] == 0.25
    assert measures["gain"]["low"] <= measures["gain"]["value"] <= measures["gain"]["high"]
    for face in measures["faces"].values():
        assert abs(face["right"] + face["unsure"] + face["wrong"] - 1) < 0.001
    assert len(json.loads((page / "cases.json").read_text())) == 15
    assert "159 caras" in (out / "docs" / "evaluacion.md").read_text()


def test_it_gives_the_same_result_every_time(toy_photos, tmp_path):
    written = []
    for name in ("one", "two"):
        out = tmp_path / name
        out.mkdir()
        reproduce.main(["--data", str(tmp_path), "--out", str(out)])
        written.append({p.name: p.read_bytes() for p in sorted(out.rglob("*.*"))})
    assert written[0] == written[1]


def test_a_second_look_that_says_something_else_counts_as_different():
    first, second, never = (photo(number, "sad") for number in (0, 4, 1))
    twice = reproduce.looked_at_twice([first, replace(second, second_look="unclear"), never])
    assert twice["all"] == twice["sad"] == {"photos": 2, "same": 1}
    assert twice["happy"] == {"photos": 0, "same": 0}
