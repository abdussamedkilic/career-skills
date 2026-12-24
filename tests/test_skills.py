"""Every skill must keep to the format that Claude Code, Codex and Antigravity share."""

import re
from pathlib import Path

import pytest

SKILLS = sorted((Path(__file__).parents[1] / "skills").glob("*/SKILL.md"))
FILE_REFERENCE = re.compile(r"(?<![\w/])(?:SKILL_DIR/)?((?:references|assets|scripts)/[\w./-]*\w)")


def test_skills_are_found():
    assert {path.parent.name for path in SKILLS} == {"apply", "cv-from-git"}


@pytest.mark.parametrize("path", SKILLS, ids=lambda path: path.parent.name)
def test_front_matter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert match
    fields = dict(line.split(": ", 1) for line in match[1].splitlines())
    assert fields["name"] == path.parent.name
    assert 0 < len(fields["description"]) <= 1024
    assert len(text.splitlines()) < 500


@pytest.mark.parametrize("path", SKILLS, ids=lambda path: path.parent.name)
def test_referenced_files_exist(path):
    references = set(FILE_REFERENCE.findall(path.read_text(encoding="utf-8")))
    assert references
    assert not [name for name in references if not (path.parent / name).exists()]


def test_apply_skill_names_no_agent_product():
    text = next(path for path in SKILLS if path.parent.name == "apply").read_text(encoding="utf-8")
    assert not re.search(r"claude|codex|antigravity|chatgpt", text, re.IGNORECASE)
