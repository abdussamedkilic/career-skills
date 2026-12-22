"""Every CV style must offer the commands the template uses, so styles are swappable."""

import re
from pathlib import Path

import pytest

ASSETS = Path(__file__).parents[1] / "skills/cv-from-git/assets"
STYLES = ["classic", "modern", "europass"]


@pytest.mark.parametrize("style", STYLES)
def test_style_defines_every_template_command(style):
    template = (ASSETS / "cv-template.tex").read_text(encoding="utf-8")
    common = (ASSETS / "styles/cv-common.sty").read_text(encoding="utf-8")
    source = (ASSETS / f"styles/cv-{style}.cls").read_text(encoding="utf-8")
    fields = {f"cv{name}" for name in re.findall(r"^\\cv@field\{(\w+)\}", common, re.MULTILINE)}
    used = set(re.findall(r"\\((?:make)?cv\w+)", template)) - fields
    assert used
    for command in used:
        assert f"\\newcommand{{\\{command}}}" in source, command
    assert "{cvlist}" in source


@pytest.mark.parametrize("style", STYLES)
def test_style_has_preview_and_is_documented(style):
    assert (ASSETS / f"previews/{style}.png").is_file()
    skill = (ASSETS.parent / "SKILL.md").read_text(encoding="utf-8")
    assert f"`cv-{style}`" in skill
