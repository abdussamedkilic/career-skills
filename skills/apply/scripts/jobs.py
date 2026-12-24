#!/usr/bin/env python3
"""Keep a local log of job postings, so none is shown or applied to twice.

The log is ~/.career-skills/apply/jobs.json. The script never goes online.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

# "unclear" is written right before submitting, so an interrupted run cannot apply twice.
APPLICATION = ("unclear", "applied", "interview", "rejected", "offer")
STATUSES = ("listed", "skipped", *APPLICATION)
LEGAL_FORMS = frozenset(
    re.findall(
        r"\w+",
        "ab ag aps as bv co company corp corporation gmbh inc kg limited llc llp ltd nv oy plc pte"
        " pty pvt sa san sanayi sarl sas se sl spa srl sti tic ticaret ug ve",
    )
)
GENDER_MARK = re.compile(r"\b[mfwdhx](\s*/\s*[mfwdhx]){1,3}\b", re.IGNORECASE)
TRACKING = re.compile(r"^(utm_.*|ref|refid|trk|trackingid|gclid|fbclid|src|source)$", re.IGNORECASE)
FIXABLE = {"id", "company", "title", "place", "url", "applied_on"}
FIELDS = {"id", "company", "title", "place", "urls", "status", "reason", "added", "updated"}


class Refused(Exception):
    """A request the script will not carry out; the message goes to the user."""


# --- log -------------------------------------------------------------------


def log_file() -> Path:
    home = os.environ.get("CAREER_SKILLS_HOME") or Path.home() / ".career-skills"
    return Path(home) / "apply" / "jobs.json"


def load() -> list[dict]:
    path = log_file()
    if not path.exists():
        return []
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise Refused(f"{path} is damaged and was left as it is: {error}") from None
    if not isinstance(records, list) or not all(
        isinstance(r, dict) and r.keys() >= FIELDS for r in records
    ):
        raise Refused(f"{path} does not look like a job log and was left as it is.")
    return records


def save(records: list[dict]) -> None:
    path = log_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temp, path)


# --- matching --------------------------------------------------------------


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFKD", text.replace("ı", "i").replace("İ", "I"))
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold()
    return re.findall(r"[\w+#]+", text.replace(".", ""))


def company_key(name: str) -> str:
    parts = words(name)
    while len(parts) > 1 and parts[-1] in LEGAL_FORMS:
        parts.pop()
    return " ".join(parts)


def title_key(title: str) -> str:
    return " ".join(words(GENDER_MARK.sub(" ", title)))


def posting_key(url: str) -> tuple[str, str]:
    """Site and posting ID, the same for every address of one posting."""
    parts = urlsplit(url)
    host = (parts.hostname or "").removeprefix("www.")
    query = dict(parse_qsl(parts.query))
    if host == "linkedin.com" or host.endswith(".linkedin.com"):
        found = re.search(r"/jobs/view/(?:[^/]*-)?(\d+)", parts.path)
        number = found.group(1) if found else query.get("currentJobId")
        if number:
            return "linkedin", number
    if re.search(r"(^|\.)indeed\.[a-z.]+$", host):
        number = query.get("jk") or query.get("vjk")
        if number:
            return "indeed", number
    kept = urlencode(sorted((k, v) for k, v in query.items() if not TRACKING.match(k)))
    return host, f"{parts.path.rstrip('/')}?{kept}"


def related_company(posting: dict, records: list[dict]) -> list[dict]:
    """Records of the same company, also when one name is a longer form of the other."""
    key = company_key(posting["company"]) + " "
    keys = ((r, company_key(r["company"]) + " ") for r in records)
    return [r for r, other in keys if key.startswith(other) or other.startswith(key)]


def find(posting: dict, records: list[dict]) -> dict | None:
    """The record of this posting, also when it was found on another site."""
    key = posting_key(posting.get("url") or "")
    for record in records:
        if key in map(posting_key, record["urls"]):
            return record
    company = company_key(posting["company"])
    for record in records:
        if company_key(record["company"]) != company:
            continue
        sites = {posting_key(url)[0] for url in record["urls"]}
        # The same title under a new ID on the same site is a repost or a second opening.
        if key[0] not in sites and title_key(record["title"]) == title_key(posting["title"]):
            return record
    return None


# --- commands --------------------------------------------------------------


def describe(record: dict) -> str:
    when = record.get("applied_on")
    parts = [
        f"#{record['id']}",
        record["status"],
        f"applied {when}" if when else f"updated {record['updated']}",
        record["company"],
        record["title"],
        record["place"],
        record["reason"],
    ]
    return " | ".join(p for p in parts if p)


def checked(posting: object, where: str, need_url: bool) -> dict:
    if not isinstance(posting, dict):
        raise Refused(f"{where}: expected an object with company, title, url and place.")
    for field in ("company", "title", "url") if need_url else ("company", "title"):
        if not isinstance(posting.get(field), str) or not posting[field].strip():
            raise Refused(f"{where}: {field} is missing.")
    if posting.get("url") and not urlsplit(posting["url"]).hostname:
        raise Refused(f"{where}: url must be a full address.")
    return posting


def read_list(file: str) -> list:
    raw = sys.stdin.buffer.read() if file == "-" else Path(file).read_bytes()
    try:
        found = json.loads(raw.decode("utf-8-sig"))
    except ValueError as error:
        raise Refused(f"Not valid JSON: {error}") from None
    if not isinstance(found, list):
        raise Refused("Expected a JSON list.")
    return found


def read_postings(file: str, need_url: bool = True) -> list[dict]:
    found = read_list(file)
    return [checked(item, f"Posting {number}", need_url) for number, item in enumerate(found, 1)]


def set_applied_on(record: dict, value: str, where: str) -> None:
    if value == "unknown":
        record.pop("applied_on", None)
        return
    try:
        record["applied_on"] = day(value)
    except (argparse.ArgumentTypeError, TypeError):
        raise Refused(f"{where}: applied_on: use YYYY-MM-DD or unknown.") from None


def change_status(record: dict, status: str, reason: str | None, again: bool = False) -> None:
    today = date.today().isoformat()
    old = record["status"]
    if old in APPLICATION and not again:
        confirms = status == "applied" and old == "unclear"
        if status not in APPLICATION or (status in ("unclear", "applied") and not confirms):
            raise Refused(
                f"There is already an application: {describe(record)}\n"
                "Nothing was changed. Use set --again only if the user wants to apply a second time."
            )
    if status == "unclear" or (status == "applied" and old != "unclear"):
        record["applied_on"] = today
    if reason is not None or status != old:
        record["reason"] = reason or ""
    record["status"] = status
    record["updated"] = today


def cmd_check(args: argparse.Namespace) -> None:
    postings = read_postings(args.file)
    records = load()
    this_run: list[dict] = []
    for posting in postings:
        if find(posting, this_run):
            continue
        this_run.append({**posting, "urls": [posting["url"]]})
        known = find(posting, records)
        history = [known] if known else related_company(posting, records)
        label = "SEEN" if known else "SAME COMPANY" if history else "NEW"
        line = [posting["company"], posting["title"], posting.get("place"), posting["url"]]
        print(f"{label}: {' | '.join(p for p in line if p)}")
        for record in history:
            print(f"    {describe(record)}")


def cmd_add(args: argparse.Namespace) -> None:
    postings = read_postings(args.file, need_url=False)
    records = load()
    today = date.today().isoformat()
    stored = []
    for number, posting in enumerate(postings, 1):
        status = posting.get("status", "listed")
        if status not in STATUSES:
            raise Refused(f"Posting {number}: status must be one of {', '.join(STATUSES)}.")
        record = find(posting, records)
        if not record:
            record = {
                "id": max((r["id"] for r in records), default=0) + 1,
                "company": posting["company"],
                "title": posting["title"],
                "place": "",
                "urls": [],
                "status": "listed",
                "reason": "",
                "added": today,
                "updated": today,
            }
            records.append(record)
        change_status(record, status, posting.get("reason"))
        if posting.get("applied_on"):
            set_applied_on(record, posting["applied_on"], f"Posting {number}")
        record["place"] = posting.get("place") or record["place"]
        if posting.get("url") and posting["url"] not in record["urls"]:
            record["urls"].append(posting["url"])
        stored.append(record)
    save(records)
    for record in stored:
        print(describe(record))


def cmd_set(args: argparse.Namespace) -> None:
    records = load()
    record = next((r for r in records if r["id"] == args.id), None)
    if not record:
        raise Refused(f"No posting #{args.id} in the log.")
    change_status(record, args.status, args.reason, args.again)
    save(records)
    print(describe(record))


def cmd_fix(args: argparse.Namespace) -> None:
    """Correct details only. The status has its own command with its own checks."""
    records = load()
    fixed = []
    for number, change in enumerate(read_list(args.file), 1):
        where = f"Correction {number}"
        if not isinstance(change, dict) or not {"id"} < change.keys() <= FIXABLE:
            raise Refused(f"{where}: expected id and one or more of {', '.join(sorted(FIXABLE))}.")
        if not all(isinstance(v, str) and v.strip() for k, v in change.items() if k != "id"):
            raise Refused(f"{where}: values must be text and not empty.")
        record = next((r for r in records if r["id"] == change["id"]), None)
        if not record:
            raise Refused(f"{where}: no posting #{change['id']} in the log.")
        if "applied_on" in change:
            if record["status"] not in APPLICATION:
                raise Refused(f"{where}: #{record['id']} is not an application.")
            set_applied_on(record, change["applied_on"], where)
        if "url" in change:
            if not urlsplit(change["url"]).hostname:
                raise Refused(f"{where}: url must be a full address.")
            key = posting_key(change["url"])
            owner = next((r for r in records if key in map(posting_key, r["urls"])), None)
            if owner and owner is not record:
                raise Refused(f"{where}: this address belongs to {describe(owner)}")
            if not owner:
                record["urls"].append(change["url"])
        for field in ("company", "title", "place"):
            record[field] = change.get(field, record[field])
        record["updated"] = date.today().isoformat()
        fixed.append(record)
    save(records)
    for record in fixed:
        print(describe(record))


def cmd_list(args: argparse.Namespace) -> None:
    records = [
        r
        for r in load()
        if (not args.status or r["status"] in args.status)
        and (not args.company or company_key(args.company) in company_key(r["company"]))
        and (not args.since or r["updated"] >= args.since)
    ]
    for record in sorted(records, key=lambda r: (r["updated"], r["id"]), reverse=True):
        print(describe(record))
    if not records:
        print("No postings found in the log.")


def day(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jobs.py", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("check", help="compare found postings with the log")
    p.add_argument("file", help="JSON list of {company, title, url, place}, or - for stdin")
    p.set_defaults(run=cmd_check)

    p = commands.add_parser("add", help="store postings")
    p.add_argument("file", help="as for check; each may also have status, reason and applied_on")
    p.set_defaults(run=cmd_add)

    p = commands.add_parser("set", help="change the status of a posting in the log")
    p.add_argument("id", type=int)
    p.add_argument("status", choices=STATUSES)
    p.add_argument("--reason")
    p.add_argument("--again", action="store_true", help="the user wants to apply a second time")
    p.set_defaults(run=cmd_set)

    p = commands.add_parser("fix", help="correct the details of stored postings")
    p.add_argument("file", help="JSON list of {id, company, title, place, url, applied_on}")
    p.set_defaults(run=cmd_fix)

    p = commands.add_parser("list", help="print the log, newest first")
    p.add_argument("--status", nargs="+", choices=STATUSES)
    p.add_argument("--company")
    p.add_argument("--since", type=day, metavar="YYYY-MM-DD")
    p.set_defaults(run=cmd_list)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        args = build_parser().parse_args(argv)
        args.run(args)
    except SystemExit as stop:
        return int(stop.code or 0)
    except (Refused, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
