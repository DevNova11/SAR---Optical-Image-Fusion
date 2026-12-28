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
