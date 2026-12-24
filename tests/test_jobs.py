"""Tests for jobs.py. Every company here is made up."""

import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "skills/apply/scripts/jobs.py"
spec = importlib.util.spec_from_file_location("jobs", SCRIPT)
jobs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jobs)

LINKEDIN = "https://www.linkedin.com/jobs/view/{}/"
INDEED = "https://tr.indeed.com/viewjob?jk={}"


@pytest.fixture(autouse=True)
def log(tmp_path, monkeypatch):
    monkeypatch.setenv("CAREER_SKILLS_HOME", str(tmp_path / "home"))
    return tmp_path / "home/apply/jobs.json"


@pytest.fixture
def run(capsys):
    def _run(*args, code=0):
        actual = jobs.main([str(a) for a in args])
        out, err = capsys.readouterr()
        assert actual == code, err
        return out if code == 0 else err

    return _run


@pytest.fixture
def check(run, tmp_path):
    def _check(*postings, code=0):
        file = tmp_path / "found.json"
        file.write_text(json.dumps(postings), encoding="utf-8")
        return run("check", file, code=code)

    return _check


def posting(company="Example Ltd", title="Data Engineer", url=None, place="Remote", **more):
    url = url or LINKEDIN.format(1)
    return {"company": company, "title": title, "url": url, "place": place, **more}


@pytest.fixture
def add(run, tmp_path):
    def _add(status, *args, code=0, **more):
        file = tmp_path / "add.json"
        file.write_text(json.dumps([posting(*args, status=status, **more)]), encoding="utf-8")
        return run("add", file, code=code)

    return _add


def test_unknown_posting_is_new_and_check_stores_nothing(check, log):
    assert check(posting()).startswith("NEW")
    assert not log.exists()


@pytest.mark.parametrize(
    "url",
    [
        "https://www.linkedin.com/jobs/view/1/?trk=abc",
        "https://tr.linkedin.com/jobs/view/data-engineer-at-example-1",
        "https://www.linkedin.com/jobs/search/?currentJobId=1&keywords=python",
    ],
)
def test_same_linkedin_id_is_seen_whatever_the_address(add, check, url):
    add("listed")
    assert check(posting(title="Changed title", url=url)).startswith("SEEN")


def test_same_job_on_the_other_site_is_seen(add, check):
    add(
        "skipped",
        "Örnek Işık A.Ş.",
        "Data Engineer (m/f/d)",
        reason="Java",
    )
    out = check(posting("ORNEK ISIK", "data engineer", INDEED.format("ab12")))
    assert out.startswith("SEEN")
    assert "skipped" in out
    assert "Java" in out


@pytest.mark.parametrize(
    ("one", "two"),
    [
        ("Örnek A.Ş.", "ornek"),
        ("Sample GmbH & Co. KG", "Sample"),
        ("Demo Yazılım San. ve Tic. Ltd. Şti.", "DEMO YAZILIM"),
        ("Example, Inc.", "example"),
        ("İnci", "inci"),
    ],
)
def test_company_names_match_without_legal_form_and_accents(one, two):
    assert jobs.company_key(one) == jobs.company_key(two)


def test_company_name_that_looks_like_a_legal_form_is_kept():
    assert jobs.company_key("AS Example") != jobs.company_key("Example")
    assert jobs.company_key("SE") == "se"


def test_other_or_reposted_job_at_same_company_is_shown_with_history(add, check):
    add("rejected")
    for other in (
        posting(title="AI Engineer", url=LINKEDIN.format(2)),
        posting(url=LINKEDIN.format(3)),
    ):
        out = check(other)
        assert out.startswith("SAME COMPANY")
        assert "rejected" in out


def test_repeats_within_one_search_are_listed_once(check):
    out = check(posting(), posting(), posting(url=INDEED.format("ab12")))
    assert out.count("NEW") == 1


def test_second_application_is_blocked(add, run):
    add("applied")
    assert "already" in add("applied", code=2)
    assert "already" in add("unclear", code=2)
    assert "already" in add("applied", "EXAMPLE", "Data engineer", INDEED.format("ab12"), code=2)
    run("set", 1, "unclear", code=2)
    run("set", 1, "unclear", "--again")
    run("set", 1, "applied")


def test_interrupted_submission_blocks_a_retry_until_confirmed(add, run):
    add("unclear")
    assert "already" in add("unclear", code=2)
    add("applied")
    assert "applied" in run("list")


def test_application_is_not_downgraded(add):
    add("applied")
    add("listed", code=2)
    add("skipped", code=2)
    add("interview")


def test_status_update_by_number_keeps_the_application_date(add, run, log):
    add("applied")
    run("set", 1, "rejected", "--reason", "mail")
    (record,) = json.loads(log.read_text(encoding="utf-8"))
    assert record["status"] == "rejected"
    assert record["applied_on"]
    run("set", 9, "rejected", code=2)


def test_list_filters(add, run):
    add("applied")
    add("skipped", "Sample GmbH", "AI Engineer", LINKEDIN.format(2))
    assert "Sample" not in run("list", "--status", "applied")
    assert "Example" not in run("list", "--company", "sample")
    assert "No postings" in run("list", "--since", "2999-01-01")
    run("list", "--since", "yesterday", code=2)


def test_damaged_log_is_refused_and_left_alone(add, check, log):
    log.parent.mkdir(parents=True)
    for content in ("{broken", '{"a": 1}', '[{"id": 1}]'):
        log.write_text(content, encoding="utf-8")
        assert "jobs.json" in add("listed", code=2)
        check(posting(), code=2)
        assert log.read_text(encoding="utf-8") == content


def test_incomplete_input_is_refused(check, run, tmp_path):
    assert "company" in check({"title": "x", "url": "https://example.com"}, code=2)
    (tmp_path / "bad.json").write_text("nope", encoding="utf-8")
    run("check", tmp_path / "bad.json", code=2)
    run("add", tmp_path / "missing.json", code=2)


def test_refused_batch_stores_nothing(add, run, tmp_path):
    add("applied")
    file = tmp_path / "batch.json"
    new = posting("Sample GmbH", url=LINKEDIN.format(2))
    file.write_text(json.dumps([new, posting(status="skipped")]), encoding="utf-8")
    run("add", file, code=2)
    assert "Sample" not in run("list")
    file.write_text(json.dumps([{**new, "status": "sent"}]), encoding="utf-8")
    assert "status" in run("add", file, code=2)


def test_earlier_application_without_address_can_be_stored(run, check, tmp_path):
    file = tmp_path / "old.json"
    old = {"company": "Example Ltd", "title": "Data Engineer", "status": "applied"}
    file.write_text(json.dumps([old]), encoding="utf-8")
    run("add", file)
    assert check(posting()).startswith("SEEN")
    assert check(posting(title="AI Engineer")).startswith("SAME COMPANY")
    assert "url" in check({"company": "Example Ltd", "title": "Data Engineer"}, code=2)


def test_longer_company_name_shows_history_but_hides_nothing(add, check):
    add("rejected", "Example", "Data Engineer")
    out = check(posting("Example Business Solutions", url=INDEED.format("ab12")))
    assert out.startswith("SAME COMPANY")
    assert check(posting("Exampleton", url=LINKEDIN.format(2))).startswith("NEW")


def test_date_of_an_earlier_application_is_kept(add, log):
    add("applied", applied_on="2025-11-03")
    add("applied", "Sample GmbH", url=LINKEDIN.format(2), applied_on="unknown")
    first, second = json.loads(log.read_text(encoding="utf-8"))
    assert first["applied_on"] == "2025-11-03"
    assert "applied_on" not in second
    assert "applied_on" in add("applied", "Demo", url=LINKEDIN.format(3), applied_on="May", code=2)


@pytest.fixture
def fix(run, tmp_path):
    def _fix(*changes, code=0):
        file = tmp_path / "fix.json"
        file.write_text(json.dumps(changes), encoding="utf-8")
        return run("fix", file, code=code)

    return _fix


def test_details_of_an_application_can_be_corrected(add, fix, check, log):
    add("applied", title="Unknown role", url=INDEED.format("ab12"), applied_on="unknown")
    fix({"id": 1, "title": "AI Engineer", "applied_on": "2025-08-20", "url": LINKEDIN.format(7)})
    (record,) = json.loads(log.read_text(encoding="utf-8"))
    assert (record["title"], record["applied_on"]) == ("AI Engineer", "2025-08-20")
    assert record["status"] == "applied"
    assert check(posting(title="Other", url=LINKEDIN.format(7))).startswith("SEEN")
    fix({"id": 1, "applied_on": "unknown"})
    assert "applied_on" not in json.loads(log.read_text(encoding="utf-8"))[0]


@pytest.mark.parametrize(
    "change",
    [
        {"id": 9, "title": "AI Engineer"},
        {"id": 1, "status": "listed"},
        {"id": 1, "title": " "},
        {"id": 1, "applied_on": "May"},
        {"id": 1, "url": "example.com"},
        {"id": 1, "url": LINKEDIN.format(2)},
        {"id": 1},
        "text",
    ],
)
def test_refused_correction_changes_nothing(add, fix, log, change):
    add("applied")
    add("listed", "Sample GmbH", url=LINKEDIN.format(2))
    before = log.read_text(encoding="utf-8")
    fix({"id": 2, "title": "Changed"}, change, code=2)
    assert log.read_text(encoding="utf-8") == before


def test_a_posting_that_was_only_listed_gets_no_application_date(add, fix):
    add("listed")
    assert "application" in fix({"id": 1, "applied_on": "2025-08-20"}, code=2)
