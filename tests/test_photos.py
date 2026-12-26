import hashlib
import re
from collections import Counter
from dataclasses import replace
from urllib.parse import unquote

import pytest
from conftest import photo

from mood.faces import ROOT
from mood.photos import download, listed
from mood.reader import FACES

CONTENT = b"a photo"
PHOTO = replace(photo(1, "happy"), sha256=hashlib.sha256(CONTENT).hexdigest())


def bring(photos, folder, fetch):
    said = []
    return download(photos, folder, fetch=fetch, pause=0, say=said.append), said


def test_a_photo_is_downloaded_once(tmp_path):
    asked = []

    def fetch(url):
        asked.append(url)
        return CONTENT

    for _ in range(2):
        found, _ = bring([PHOTO], tmp_path, fetch)
        assert found[PHOTO].read_bytes() == CONTENT
    assert asked == [PHOTO.url]


def test_a_photo_that_has_changed_is_left_out_and_said(tmp_path):
    found, said = bring([PHOTO], tmp_path, lambda url: b"another one")
    assert found == {}
    assert "not the same photo" in said[0]
    assert list(tmp_path.iterdir()) == []


def test_a_photo_that_is_gone_does_not_stop_the_rest(tmp_path):
    gone = photo(2, "sad")

    def fetch(url):
        if url == gone.url:
            raise OSError("404")
        return CONTENT

    found, said = bring([gone, PHOTO], tmp_path, fetch)
    assert list(found) == [PHOTO]
    assert "404" in said[0]


@pytest.fixture(scope="module")
def published():
    return listed()


def test_every_photo_says_whose_it_is_and_with_which_licence(published):
    assert len({p.sha256 for p in published}) == len(published)
    for one in published:
        assert one.author
        assert one.licence.startswith(("CC", "Public domain"))
        assert one.page.startswith("https://commons.wikimedia.org/")
        assert one.face in (*FACES, "unclear")


def title(one):
    return unquote(one.page.partition("File:")[2])


def test_an_author_is_written_in_one_way_so_that_all_their_photos_stay_together(published):
    def key(author):
        return re.sub(r"\W+|\(.*?\)|\bfrom .*|\bphoto by\b", "", author.casefold())

    authors = {photo.author for photo in published}
    assert [author for author, times in Counter(map(key, authors)).items() if times > 1] == []


def test_a_photo_and_its_crop_are_not_both_in_the_list(published):
    def key(one):
        return re.sub(r"\W+|_", "", re.sub(r"\(?crop(ped)?\)?|\.\w+$", "", title(one).casefold()))

    assert [name for name, times in Counter(map(key, published)).items() if times > 1] == []


def test_no_photo_says_that_it_is_of_a_minor(published):
    minor = re.compile(r"\b(ado|boy|child|kid|little girl|teen)\b", re.IGNORECASE)
    names = {
        title(photo).replace("_", " ") for photo in published if minor.search(title(photo).replace("_", " "))
    }
    assert names == {"Beatrice Child Villiers.jpg"}


def test_no_photo_comes_from_a_bad_moment_of_someone(published):
    bad = re.compile(
        r"\b(arrest|burial|crash|depress|earthquake|evacuat|funeral|grief|homeless|hospital|martyr|mourn|nude|patient"
        r"|porn|refugee|victim|wounded)",
        re.IGNORECASE,
    )
    said = [f"{photo.category}: {title(photo).replace('_', ' ')}" for photo in published]
    assert [one for one in said if bad.search(one)] == []


def test_the_reader_never_learned_from_the_examples_of_the_page(published):
    examples = (ROOT / "web" / "src" / "sources" / "examples.ts").read_text(encoding="utf-8")
    names = re.findall(r"\$\{COMMONS\}([^`]+)`", examples)
    authors = set(re.findall(r"author: '([^']+)'", examples))
    assert len(names) == examples.count("file: '") > 0
    assert not {f"https://commons.wikimedia.org/wiki/File:{name}" for name in names} & {
        p.page for p in published
    }
    assert not [p.author for p in published if any(p.author.startswith(author) for author in authors)]
