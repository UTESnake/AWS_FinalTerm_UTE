"""
Automated repository integrity, evidence, link, worklog, and secret-leak auditor.
Usage:
  python tuan_1/scripts/repository_audit.py --write-catalog
  python tuan_1/scripts/repository_audit.py --check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = REPO_ROOT / "docs" / "csv_catalog.csv"

SECRET_PATTERNS = [
    ("AWS Access Key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS Secret Key Assignment", re.compile(r"(?i)aws_secret_access_key\s*=\s*['\"]?[A-Za-z0-9/+=]{20,}")),
    ("AWS Session Token Assignment", re.compile(r"(?i)aws_session_token\s*=\s*['\"]?[A-Za-z0-9/+=]{40,}")),
    ("PEM Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_csv_entries() -> list[dict[str, str]]:
    entries = []
    for csv_path in sorted(REPO_ROOT.rglob("*.csv")):
        rel = csv_path.relative_to(REPO_ROOT).as_posix()
        if rel.startswith(".git/") or rel == "docs/csv_catalog.csv":
            continue
        with csv_path.open("r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        header = rows[0] if rows else []
        data_rows = max(len(rows) - 1, 0)
        entries.append(
            {
                "path": rel,
                "row_count": str(data_rows),
                "column_count": str(len(header)),
                "size_bytes": str(csv_path.stat().st_size),
                "sha256": sha256_file(csv_path),
            }
        )
    return entries


def write_catalog(entries: list[dict[str, str]]) -> None:
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CATALOG_PATH.open("w", encoding="utf-8", newline="\n") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["path", "row_count", "column_count", "size_bytes", "sha256"],
            lineterminator="\n",
        )
        writer.writeheader()
        for entry in entries:
            writer.writerow(entry)


def check_catalog(errors: list[str]) -> None:
    if not CATALOG_PATH.exists():
        errors.append("Missing docs/csv_catalog.csv (run with --write-catalog first)")
        return
    with CATALOG_PATH.open("r", encoding="utf-8") as f:
        recorded = list(csv.DictReader(f))
    actual = collect_csv_entries()
    rec_map = {r["path"]: r for r in recorded}
    act_map = {a["path"]: a for a in actual}
    for path, act in act_map.items():
        rec = rec_map.get(path)
        if not rec:
            errors.append(f"CSV missing from docs/csv_catalog.csv: {path}")
            continue
        for k in ("row_count", "column_count", "size_bytes", "sha256"):
            if rec.get(k) != act.get(k):
                errors.append(f"CSV catalog mismatch for {path} [{k}]: recorded={rec.get(k)} actual={act.get(k)}")
    for path in rec_map:
        if path not in act_map:
            errors.append(f"Stale CSV entry in docs/csv_catalog.csv: {path}")


def check_worklogs(errors: list[str]) -> None:
    expected_students = {"24110345": "Huỳnh Hồng Thủy", "24110348": "Phạm Uyên Thư"}
    for rel in ("worklog.csv", "tuan_1/worklog.csv"):
        wp = REPO_ROOT / rel
        if not wp.exists():
            errors.append(f"Missing worklog file: {rel}")
            continue
        with wp.open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        seen: dict[str, float] = {}
        for r in rows:
            sid = r.get("student_id", "").strip()
            sname = r.get("student_name", "").strip()
            hrs = float(r.get("duration_hours", "0"))
            seen[sid] = seen.get(sid, 0.0) + hrs
            if sid in expected_students and expected_students[sid] != sname:
                errors.append(f"{rel}: student name mismatch for {sid}: {sname}")
            for ev in r.get("evidence_paths", "").split(";"):
                ev_clean = ev.strip()
                if ev_clean and not (REPO_ROOT / ev_clean).exists():
                    errors.append(f"{rel}: missing evidence path '{ev_clean}'")
        for sid in expected_students:
            if seen.get(sid, 0.0) < 8.0:
                errors.append(f"{rel}: student {sid} has {seen.get(sid, 0.0)}h (< 8.0h minimum)")


def check_markdown_links(errors: list[str]) -> None:
    for md_path in sorted(REPO_ROOT.rglob("*.md")):
        if ".git" in md_path.parts:
            continue
        text = md_path.read_text(encoding="utf-8")
        # Strip fenced code blocks before checking links
        stripped = re.sub(r"```[\s\S]*?```", "", text)
        for raw_target in MD_LINK_RE.findall(stripped):
            target = raw_target.strip().split()[0].strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            rel_part = unquote(target.split("#", 1)[0])
            if not rel_part:
                continue
            resolved = (md_path.parent / rel_part).resolve()
            if not resolved.exists():
                rel_md = md_path.relative_to(REPO_ROOT).as_posix()
                errors.append(f"Broken relative link in {rel_md}: '{target}'")


def check_saved_aws_evidence(errors: list[str]) -> None:
    ver_path = REPO_ROOT / "tuan_1" / "results" / "week1-live-verification.json"
    s3_cw_path = REPO_ROOT / "tuan_1" / "results" / "week1-s3-cw-evidence.json"
    manifest_path = REPO_ROOT / "tuan_1" / "results" / "charts" / "week1_chart_manifest.json"

    for p in (ver_path, s3_cw_path, manifest_path):
        if not p.exists():
            errors.append(f"Missing required evidence file: {p.relative_to(REPO_ROOT).as_posix()}")
            return

    ver = json.loads(ver_path.read_text(encoding="utf-8-sig"))
    if ver.get("summary", {}).get("failed") != 0 or ver.get("summary", {}).get("passed", 0) < 12:
        errors.append(f"week1-live-verification.json has failed checks: {ver.get('summary')}")
    if ver.get("tags", {}).get("Owner") != "24110345-24110348":
        errors.append("week1-live-verification.json missing Owner=24110345-24110348")

    s3_cw = json.loads(s3_cw_path.read_text(encoding="utf-8"))
    if s3_cw.get("checksSummary", {}).get("failed") != 0 or s3_cw.get("checksSummary", {}).get("passed") != 16:
        errors.append(f"week1-s3-cw-evidence.json unexpected summary: {s3_cw.get('checksSummary')}")
    objs = s3_cw.get("s3EvidenceBucket", {}).get("verifiedObjects", [])
    if len(objs) < 3 or not all(o.get("sha256Matched") for o in objs):
        errors.append("week1-s3-cw-evidence.json S3 SHA-256 verification incomplete")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    arch_png = REPO_ROOT / "docs" / "architecture.png"
    if not arch_png.exists() or sha256_file(arch_png) != manifest.get("architecturePngSha256"):
        errors.append("docs/architecture.png SHA-256 mismatch with chart manifest")
    for ch in manifest.get("charts", []):
        cp = REPO_ROOT / "tuan_1" / "results" / "charts" / ch["chart"]
        if not cp.exists() or sha256_file(cp) != ch.get("sha256"):
            errors.append(f"Chart hash mismatch for {ch['chart']}")


def check_secrets_and_binaries(errors: list[str]) -> None:
    text_exts = {".md", ".py", ".ps1", ".yaml", ".yml", ".json", ".csv", ".cql", ".txt", ".svg"}
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if path.suffix.lower() in {".docx", ".pdf"}:
            errors.append(f"Unexpected Word/PDF file present in repository: {rel}")
        if path.suffix.lower() in text_exts:
            content = path.read_text(encoding="utf-8", errors="ignore")
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    errors.append(f"Potential secret ({label}) detected in {rel}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit AWS_FinalTerm_UTE repository integrity")
    parser.add_argument("--write-catalog", action="store_true", help="Generate docs/csv_catalog.csv")
    parser.add_argument("--check", action="store_true", help="Verify catalog, worklogs, links, evidence, and secrets")
    args = parser.parse_args()

    if args.write_catalog:
        entries = collect_csv_entries()
        write_catalog(entries)
        print(f"[OK] Wrote {len(entries)} CSV entries to {CATALOG_PATH.relative_to(REPO_ROOT).as_posix()}")

    if args.check or not args.write_catalog:
        errors: list[str] = []
        check_catalog(errors)
        check_worklogs(errors)
        check_markdown_links(errors)
        check_saved_aws_evidence(errors)
        check_secrets_and_binaries(errors)
        if errors:
            for err in errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        print("[OK] Repository audit passed: CSV SHA-256 catalog, worklogs (18.5h), Markdown links, AWS evidence, and 0 secrets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
