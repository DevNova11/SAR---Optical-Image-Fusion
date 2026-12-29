"""backend/web/cache.py ResultDir: a result folder is published once; a twin request that finishes second keeps the
first one's folder (identical by construction) instead of failing, and an error drops the temp folder.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.web import cache as C  # noqa: E402


def _write(d, name, text):
    with open(os.path.join(d, name), "w") as f:
        f.write(text)


def test_publishes_and_drops_temp(tmp_path):
    final = str(tmp_path / "abc")
    with C.ResultDir(final) as tmp:
        _write(tmp, "manifest.json", "{}")
    assert os.listdir(final) == ["manifest.json"] and os.listdir(tmp_path) == ["abc"]


def test_twin_that_publishes_between_check_and_rename(tmp_path, monkeypatch):
    """Both requests saw no folder; the twin renames first. The loser must keep the twin's folder, not raise."""
    final = str(tmp_path / "abc")
    real_replace = os.replace

    def twin_first(src, dst):
        if dst == final and not os.path.isdir(final):
            os.makedirs(final)
            _write(final, "manifest.json", "twin")
            raise PermissionError(5, "Access is denied")  # what Windows says when the folder now exists
        return real_replace(src, dst)

    monkeypatch.setattr(C.os, "replace", twin_first)
    with C.ResultDir(final) as tmp:
        _write(tmp, "manifest.json", "mine")
    with open(os.path.join(final, "manifest.json")) as f:
        assert f.read() == "twin"
    assert os.listdir(tmp_path) == ["abc"]  # the temp folder is gone


def test_a_failed_rename_without_a_twin_still_raises(tmp_path, monkeypatch):
    final = str(tmp_path / "abc")

    def broken(src, dst):
        raise PermissionError(5, "Access is denied")

    monkeypatch.setattr(C.os, "replace", broken)
    with pytest.raises(PermissionError):
        with C.ResultDir(final) as tmp:
            _write(tmp, "manifest.json", "mine")
    assert os.listdir(tmp_path) == []


def test_an_error_inside_drops_the_temp_folder(tmp_path):
    final = str(tmp_path / "abc")
    with pytest.raises(ValueError):
        with C.ResultDir(final) as tmp:
            _write(tmp, "manifest.json", "{}")
            raise ValueError("boom")
    assert os.listdir(tmp_path) == []


def test_a_file_a_twin_request_published_is_kept_instead_of_failing(tmp_path, monkeypatch):
    """Two requests draw the same layer at once: Windows refuses the second rename while the first file is open."""
    path = str(tmp_path / "s2_rgb.png")
    calls = []

    def refused(src, dst):
        calls.append(src)
        if not os.path.exists(path):
            _write(str(tmp_path), "s2_rgb.png", "twin")
        raise PermissionError(5, "Access is denied")

    monkeypatch.setattr(C.time, "sleep", lambda s: None)
    monkeypatch.setattr(C.os, "replace", refused)
    C.write_bytes(path, b"twin")
    assert len(calls) == 5 and os.listdir(tmp_path) == ["s2_rgb.png"]  # tried again, then no temp file left behind


def test_a_refused_file_write_is_tried_again_and_raises_only_without_a_twin(tmp_path, monkeypatch):
    path = str(tmp_path / "a.json")
    real_replace, left = os.replace, [2]

    def twice_refused(src, dst):
        if left[0]:
            left[0] -= 1
            raise PermissionError(5, "Access is denied")
        return real_replace(src, dst)

    monkeypatch.setattr(C.time, "sleep", lambda s: None)
    monkeypatch.setattr(C.os, "replace", twice_refused)
    C.write_json(path, {"x": 1})
    assert C.read_json(path) == {"x": 1}
    left[0] = 99
    with pytest.raises(PermissionError):
        C.write_json(str(tmp_path / "b.json"), {"x": 2})
    assert os.listdir(tmp_path) == ["a.json"]


def test_an_older_file_is_never_passed_off_as_the_new_one(tmp_path, monkeypatch):
    """A redraw after new data must fail loudly, not leave the old picture in place as if it were current."""
    path = str(tmp_path / "cloudy.png")
    _write(str(tmp_path), "cloudy.png", "old")

    def refused(src, dst):
        raise PermissionError(5, "Access is denied")

    monkeypatch.setattr(C.time, "sleep", lambda s: None)
    monkeypatch.setattr(C.os, "replace", refused)
    with pytest.raises(PermissionError):
        C.write_bytes(path, b"new")
    assert os.listdir(tmp_path) == ["cloudy.png"]
