"""Check local Markdown links and the structure of recorded CSV data."""

import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
# The documentation uses inline Markdown links with simple destinations.
LINK = re.compile(r"\]\(([^\s)]+)\)")


def check_links():
    errors = []
    for path in [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md")),
                 *sorted((ROOT / "experiments").rglob("*.md")),
                 *sorted((ROOT / "results").rglob("*.md"))]:
        for destination in LINK.findall(path.read_text(encoding="utf-8")):
            link = urlsplit(destination)
            if link.scheme or link.netloc or not link.path:
                continue
            target = (path.parent / unquote(link.path)).resolve()
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: missing local target {destination}")
    return errors


def check_csv():
    errors = []
    datasets = sorted((ROOT / "results").rglob("*.csv"))
    if not datasets:
        return ["No experimental CSV datasets found"]
    for path in datasets:
        name = path.relative_to(ROOT)
        with path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            try:
                headers = reader.fieldnames or []
                if not headers or any(not h for h in headers) or len(set(headers)) != len(headers):
                    errors.append(f"{name}: invalid CSV header")
                count = 0
                for row in reader:
                    count += 1
                    if None in row or any(v is None or not v.strip() for v in row.values()):
                        errors.append(f"{name}: incomplete or malformed row {reader.line_num}")
                        continue
                    if {"http_requests", "http_200", "failed_http_requests"} <= row.keys():
                        try:
                            total, successful, failed = (int(row[k]) for k in (
                                "http_requests", "http_200", "failed_http_requests"))
                            if min(total, successful, failed) < 0 or total != successful + failed:
                                raise ValueError("inconsistent request counts")
                        except ValueError as exc:
                            errors.append(f"{name}: row {reader.line_num}: {exc}")
                if count == 0:
                    errors.append(f"{name}: no data rows")
            except csv.Error as exc:
                errors.append(f"{name}: {exc}")
    return errors


if __name__ == "__main__":
    problems = check_links() + check_csv()
    if problems:
        raise SystemExit("\n".join(problems))
    print("Local Markdown link targets and CSV structure passed validation.")
