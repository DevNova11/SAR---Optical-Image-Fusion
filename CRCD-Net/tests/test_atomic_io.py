"""utils.atomic_io.replace_with_retry: retries a transient Windows/OneDrive lock, re-raises a persistent one."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import atomic_io  # noqa: E402


def _files(tmp_path):
    src, dst = tmp_path / "a.json.tmp", tmp_path / "a.json"
    src.write_text("new")
    dst.write_text("old")
    return str(src), str(dst)


def test_plain_replace(tmp_path):
    src, dst = _files(tmp_path)
    atomic_io.replace_with_retry(src, dst, sleep=lambda s: None)
    assert open(dst).read() == "new" and not os.path.exists(src)


def test_transient_lock_is_retried(tmp_path, monkeypatch):
    src, dst = _files(tmp_path)
    real, calls, waits = os.replace, [], []

    def flaky(a, b):
        calls.append(1)
        if len(calls) < 3:
            raise PermissionError(13, "Access is denied")
        real(a, b)

    monkeypatch.setattr(atomic_io.os, "replace", flaky)
    atomic_io.replace_with_retry(src, dst, delay=0.1, sleep=waits.append)
    assert len(calls) == 3 and waits == [0.1, 0.2]
    assert open(dst).read() == "new"


def test_persistent_lock_raises(tmp_path, monkeypatch):
    src, dst = _files(tmp_path)

    def locked(a, b):
        raise PermissionError(13, "Access is denied")

    monkeypatch.setattr(atomic_io.os, "replace", locked)
    with pytest.raises(PermissionError):
        atomic_io.replace_with_retry(src, dst, tries=4, sleep=lambda s: None)
    assert open(dst).read() == "old"
