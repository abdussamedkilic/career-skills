"""Tests for scan.py. Every repository here is made up and lives in tmp_path."""

import importlib.util
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "skills/cv-from-git/scripts/scan.py"
spec = importlib.util.spec_from_file_location("scan", SCRIPT)
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

ME = ("Ali Kılıç", "ali@example.com")
OTHER = ("Jane Colleague", "jane@corp.example")


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    config = tmp_path / "gitconfig"
    config.write_text(
        "[user]\n\tname = Ali Kılıç\n\temail = ali@example.com\n"
        "[init]\n\tdefaultBranch = main\n[core]\n\tautocrlf = false\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("CAREER_SKILLS_HOME", str(tmp_path / "home"))


@pytest.fixture
def ws(tmp_path):
    path = tmp_path / "ws"
    path.mkdir()
    return path


def git(repo, *args, **env):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        env={**os.environ, **env},
        capture_output=True,
        check=False,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def init(path):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q")
    return path


def commit(repo, message, files=None, who=ME, date="2024-03-05T10:00:00+00:00"):
    for name, text in (files or {f"{abs(hash(message))}.py": "x = 1\n"}).items():
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    git(repo, "add", "-A", "-f")
    git(
        repo,
        "commit",
        "-q",
        "-m",
        message,
        GIT_AUTHOR_NAME=who[0],
        GIT_AUTHOR_EMAIL=who[1],
        GIT_AUTHOR_DATE=date,
        GIT_COMMITTER_DATE=date,
    )
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def run(capsys):
    def _run(*args, code=0):
        actual = scan.main([str(a) for a in args])
        out = capsys.readouterr()
        assert actual == code, out.out + out.err
        return out.out + out.err

    return _run


def approve_all(run, ws):
    run("scan", ws)
    run("approve", "--identity", ME[1], "--all-repos")


def test_finds_nested_bare_and_worktree_once(ws, run):
    outer = init(ws / "outer")
    commit(outer, "one")
    commit(init(outer / "libs/inner"), "two")
    git(outer, "worktree", "add", "-q", str(ws / "outer-wt"), "-b", "side")
    git(ws, "clone", "-q", "--bare", str(outer), str(ws / "mirror.git"))
    out = run("scan", ws)
    assert "Found 3 repositories" in out
    assert "outer/libs/inner" in out
    assert "mirror.git" in out


def test_summary_hides_messages_and_colleagues(ws, run):
    repo = init(ws / "api")
    commit(repo, "Secret project falcon")
    commit(repo, "Jane work", who=OTHER)
    out = run("scan", ws)
    assert "falcon" not in out
    assert "Jane" not in out and OTHER[1] not in out
    assert "1 other identity" in out


def test_suggests_similar_identities(ws, run):
    repo = init(ws / "api")
    commit(repo, "a")
    commit(repo, "b", who=("Ali Kilic", "ali.kilic@oldjob.example"))
    commit(repo, "c", who=("akilic", "123+ali@users.noreply.github.com"))
    out = run("scan", ws)
    assert "ali.kilic@oldjob.example" in out
    assert "123+ali@users.noreply.github.com" in out


def test_consent_gate(ws, run):
    sha = commit(init(ws / "api"), "Hidden message")
    run("scan", ws)
    assert "Hidden" not in run("show", "api", code=2)
    run("diff", "api", sha, code=2)
    run("approve", "--repo", "api")
    assert "identity" in run("show", "api", code=2)
    run("approve", "--identity", ME[1])
    assert "Hidden message" in run("show", "api")
    run("approve", "--revoke", "api")
    run("show", "api", code=2)


def test_unmerged_branches_in_merges_and_stashes_out(ws, run):
    repo = init(ws / "api")
    commit(repo, "base")
    git(repo, "switch", "-q", "-c", "feature")
    commit(repo, "Unmerged feature", {"f.py": "1\n"})
    git(repo, "switch", "-q", "-c", "merged", "main")
    commit(repo, "Merged work", {"m.py": "1\n"})
    git(repo, "switch", "-q", "main")
    git(repo, "merge", "-q", "--no-ff", "-m", "Merge it", "merged")
    (repo / "m.py").write_text("stashed\n")
    git(repo, "stash", "push", "-m", "my stash")
    approve_all(run, ws)
    out = run("show", "api")
    assert "Unmerged feature" in out and "Merged work" in out
    assert "Merge it" not in out and "stash" not in out


def test_duplicates_count_once(ws, run):
    repo = init(ws / "api")
    commit(repo, "base")
    git(repo, "switch", "-q", "-c", "feature")
    sha = commit(repo, "Picked", {"p.py": "1\n"})
    git(repo, "switch", "-q", "main")
    commit(repo, "between", {"b.py": "1\n"})
    git(repo, "cherry-pick", sha)
    git(ws, "clone", "-q", str(repo), str(ws / "copy"))
    approve_all(run, ws)
    assert run("show", "api").count("Picked") == 1
    out = run("show", "copy")
    assert "Picked" not in out
    assert "already listed under api" in out


def test_coauthored_marked_and_emails_removed(ws, run):
    repo = init(ws / "api")
    commit(repo, f"Pair work\n\nCo-authored-by: {ME[0]} <{ME[1]}>", who=OTHER)
    commit(repo, f"Mine\n\nAsk bob@corp.example\n\nSigned-off-by: {OTHER[0]} <{OTHER[1]}>")
    approve_all(run, ws)
    out = run("show", "api")
    assert "[co-author] Pair work" in out
    assert "Jane" not in out and "bob@corp.example" not in out


def test_shallow_and_broken_are_warnings(ws, run):
    source = init(ws / "api")
    commit(source, "one")
    commit(source, "two")
    git(ws, "clone", "-q", "--depth", "1", source.as_uri(), str(ws / "shallow"))
    broken = init(ws / "broken")
    (broken / ".git/HEAD").write_text("garbage")
    out = run("scan", ws)
    assert "shallow: shallow clone" in out
    assert "broken: " in out.split("Warnings")[1]
    assert "api" in out


def test_generated_files_not_counted(ws, run):
    repo = init(ws / "api")
    commit(repo, "Add", {"a.py": "1\n2\n", "uv.lock": "x\n" * 900, "vendor/z.js": "y\n" * 900})
    approve_all(run, ws)
    out = run("show", "api")
    assert "+2 -0" in out and "a.py" in out
    assert "uv.lock" not in out and "2 generated" in out


def test_diff_rules(ws, run):
    repo = init(ws / "api")
    token = "ghp_" + "a1B2" * 9
    mine = commit(repo, "Mine", {"a.py": f't = "{token}"\nok = 1\n', ".env": "KEY=topsecret\n"})
    theirs = commit(repo, "Theirs", who=OTHER)
    git(repo, "config", "diff.external", "echo EXTERNAL-RAN")
    approve_all(run, ws)
    out = run("diff", "api", mine)
    assert "+ok = 1" in out
    assert token not in out and "topsecret" not in out
    assert "EXTERNAL-RAN" not in out
    run("diff", "api", theirs, code=2)
    run("diff", "api", "--output=x", code=2)


def test_token_in_message_masked(ws, run):
    token = "ghp_" + "a1B2" * 9
    commit(init(ws / "api"), f"Use {token}")
    approve_all(run, ws)
    assert token not in run("show", "api")


def test_new_and_period_filters(ws, run):
    repo = init(ws / "api")
    commit(repo, "Old", date="2023-01-05T10:00:00+00:00")
    approve_all(run, ws)
    assert "Old" in run("show", "api", "--to", "2023-12")
    assert "Old" not in run("show", "api", "--from", "2023-02")
    run("recorded", "api")
    commit(repo, "Fresh")
    out = run("show", "api", "--new")
    assert "Fresh" in out and "Old" not in out


def test_recorded_only_covers_what_was_shown(ws, run):
    repo = init(ws / "api")
    commit(repo, "Seen", date="2023-01-05T10:00:00+00:00")
    commit(repo, "Unseen")
    approve_all(run, ws)
    run("show", "api", "--to", "2023-12")
    run("recorded", "api")
    assert "Unseen" in run("show", "api", "--new")


def test_approval_survives_rescan_and_repo_untouched(ws, run):
    repo = init(ws / "api")
    commit(repo, "Work")

    def snapshot():
        return {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in repo.rglob("*") if p.is_file()}

    before = snapshot()
    approve_all(run, ws)
    run("scan", ws)
    assert "Work" in run("show", "api")
    assert snapshot() == before


def test_partial_clone_downloads_nothing(ws, run, tmp_path):
    source = init(tmp_path / "source")
    commit(source, "Remote work", {"a.py": "1\n"})
    git(source, "config", "uploadpack.allowFilter", "true")
    git(ws, "clone", "-q", "--no-checkout", "--filter=blob:none", source.as_uri(), str(ws / "part"))
    before = git(ws / "part", "count-objects", "-v")
    approve_all(run, ws)
    out = run("show", "part")
    assert "Remote work" in out and "line counts unavailable" in out
    assert git(ws / "part", "count-objects", "-v") == before


def test_empty_workspace_and_bad_path(ws, run):
    assert "Found 0 repositories" in run("scan", ws)
    run("scan", ws / "missing", code=2)
