"""tools/build_report.py: assembling paper/report.md from the drafts, and its citation / TODO checks.

    python -I -m pytest -q tests/test_build_report.py
"""
import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("_crcd_build_report", os.path.join(ROOT, "tools", "build_report.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

DRAFTS = {
    "results_discussion.md": "# Results (draft)\n\n> note to drop\n\n## Abstract (draft)\nWe find X [Aa2001].\n\n"
                             "## 1. Results\n\n### 1.1 First\nR1 [Bb2002, Aa2001].\n\n### 1.2 Second\nR2.\n\n"
                             "## 2. Discussion\nD.\n\n## 3. Conclusion\nC.\n",
    "introduction.md": "# Introduction (draft)\n\n> note\n> more note\n\n## 1. The problem\nP.\n\n## 2. The question\nQ.\n",
    "related_work.md": "# Related work (draft)\n\n> note\n\n## 1. Cloud removal\nCR [Cc2003].\n",
    "methods.md": "# Methods (draft)\n\n> note\n\n## 1. Data\nData.\n\n### 1.1 Splits\nS.\n\n```\n# not a heading\n```\n"
                  "\n## 5. Protocol\nProt.\n\n## 6. Results\nDuplicate results, left out.\n",
    "limitations.md": "# Limitations (draft)\n\n> note\n\n## 1. Weak labels\nWL.\n## Phase 5: what changed\nP5.\n",
    "references.md": "# References\n\n## Verified\n\n### Group\n- **[Cc2003]** C. Third. 2003.\n- **[Aa2001]** A. First. 2001.\n"
                     "- **[Bb2002]** B. Second. 2002.\n- **[Zz2009]** Z. Unused. 2009.\n\n## ⚠ NOT verified\n\n- Someone (2010).\n",
}


def _paper(tmp_path, **override):
    for name, text in {**DRAFTS, **override}.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return str(tmp_path)


def test_build_orders_renumbers_and_drops_draft_notes(tmp_path):
    text, rep = B.build(_paper(tmp_path), today="2026-12-05")
    heads = [ln for ln in text.splitlines() if ln.startswith("## ")]
    assert heads == ["## Abstract", "## 1. Introduction", "## 2. Related work", "## 3. Data and methods", "## 4. Results",
                     "## 5. Discussion", "## 6. Limitations", "## 7. Conclusion", "## References"]
    assert "### 1.1 The problem" in text and "### 1.2 The question" in text
    assert "### 3.1 Data" in text and "#### 3.1.1 Splits" in text and "### 3.2 Protocol" in text
    assert "### 4.1 First" in text and "### 4.2 Second" in text
    assert "WL.\n\n### 6.2 Phase 5: what changed" in text  # numbered, and a blank line is added before it
    assert "Duplicate results" not in text and "note" not in text and "# not a heading" in text  # code fence kept
    assert text.index("We find X") < text.index("P.") < text.index("CR [Cc2003]")


def test_a_reference_to_a_section_follows_its_heading(tmp_path):
    d = _paper(tmp_path, **{
        "results_discussion.md": DRAFTS["results_discussion.md"].replace("D.\n", "D (section 1.2; section\n1.1), Section 1.7, 1.2 dB, `x.md` section P.\n"),
        "methods.md": DRAFTS["methods.md"].replace("Prot.", "Prot, as in section 1.1.")})
    text, rep = B.build(d)
    assert "D (section 4.2; section\n4.1), Section 1.7, 1.2 dB, `x.md` section P." in text
    assert "Prot, as in section 3.1.1." in text  # each draft counts for itself
    assert rep["lost"] == ["results_discussion.md: section 1.7"]


def test_references_hold_only_the_cited_verified_keys(tmp_path):
    text, rep = B.build(_paper(tmp_path))
    assert rep["cited"] == ["Aa2001", "Bb2002", "Cc2003"] and rep["missing"] == [] and rep["todo"] == []
    refs = text.split("## References")[1]
    assert refs.index("[Aa2001]") < refs.index("[Bb2002]") < refs.index("[Cc2003]") and "Zz2009" not in refs
    assert rep["unused_verified"] == ["Zz2009"]


def test_unverified_citation_and_todo_are_errors(tmp_path, capsys):
    bad = DRAFTS["introduction.md"].replace("P.", "P [Nn2020]. TODO: check this.")
    d = _paper(tmp_path, **{"introduction.md": bad})
    _, rep = B.build(d)
    assert rep["missing"] == ["Nn2020"] and len(rep["todo"]) == 1
    assert B.main(["--paper-dir", d]) == 1
    assert not (tmp_path / "report.md").exists()  # nothing is written when a check fails
    assert "ERROR: [Nn2020]" in capsys.readouterr().out


def test_selector_must_match_and_main_writes(tmp_path):
    with pytest.raises(ValueError, match="expected one"):
        B.select(["## 1. Results", "x"], "2. Discussion", "f.md")
    d = _paper(tmp_path)
    assert B.main(["--paper-dir", d, "--check"]) == 0 and not (tmp_path / "report.md").exists()
    assert B.main(["--paper-dir", d]) == 0 and (tmp_path / "report.md").exists()
    assert B.citations("see [Aa2001, Bb2002] and [`x.md`](x.md) and [Cc2003]") == ["Aa2001", "Bb2002", "Cc2003"]


def test_real_drafts_cite_only_verified_references_and_leave_no_todo():
    _, rep = B.build()
    assert rep["missing"] == [], rep["missing"]
    assert rep["todo"] == [], rep["todo"]
    assert rep["draft_xrefs"] == []
    assert rep["lost"] == [], rep["lost"]
