"""Leave a receipt before marking a task done: the files exist, their size and hash, the page answers.

    python3 tools/receipt.py <task-id> --file output/<task-id>/report.md [--file ...]
    python3 tools/receipt.py <task-id> --file dist/index.html --url https://example.org/ --expect "Opening hours"

Writes evidence/<task-id>/receipt.json and prints one line per check. Exit 0 only when every
check passed; a failed receipt is still written so the next agent sees what was missing.
A file must exist, be a regular file inside the workspace and be non-empty. A URL (http or
https only) must answer 2xx and, with --expect, contain that text. The URL check is the only
network call, made only when you pass --url. A receipt proves the artifact is there; it does
not replace verify.md, which proves it is right. Standard library only.
"""
import argparse
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
TASK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}")
MAX_BODY = 2_000_000


def file_check(root, name):
    path = (root / name)
    row = {"path": name, "ok": False}
    if path.is_symlink() or not path.resolve().is_relative_to(root):
        row["error"] = "outside the workspace or a symlink"
    elif not path.is_file():
        row["error"] = "missing"
    else:
        try:
            data = path.read_bytes()
        except OSError as exc:  # unreadable or vanished: a failed check, never a crash
            row["error"] = f"unreadable: {exc.strerror or exc}"
            return row
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), ok=len(data) > 0)
        if not data:
            row["error"] = "empty file"
    return row


def url_check(url, expect, timeout):
    row = {"url": url, "ok": False}
    if urlsplit(url).scheme not in ("http", "https"):
        row["error"] = "only http and https URLs are checked"
        return row
    request = Request(url, headers={"User-Agent": "agent-workspace-receipt/1"})
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310 - scheme checked above
            body = response.read(MAX_BODY)
            declared = response.headers.get("Content-Length", "")
            if declared.isdigit() and len(body) < min(int(declared), MAX_BODY):
                row.update(status=response.status, bytes=len(body),
                           error=f"response cut off: {len(body)} of {declared} bytes")
                return row
            row.update(status=response.status, final_url=response.geturl(), bytes=len(body),
                       sha256=hashlib.sha256(body).hexdigest())
    except HTTPError as exc:
        row.update(status=exc.code, error=f"HTTP {exc.code}")
        return row
    except (URLError, HTTPException, OSError, ValueError) as exc:  # IncompleteRead included
        row["error"] = f"no answer: {getattr(exc, 'reason', exc)}"
        return row
    row["ok"] = 200 <= row["status"] < 300
    if row["ok"] and expect:
        row["expect"] = expect
        row["ok"] = expect.encode("utf-8") in body
        if not row["ok"]:
            row["error"] = "expected text not found in the first 2 MB"
    elif not row["ok"]:
        row["error"] = f"HTTP {row['status']}"
    return row


def write_receipt(root, task, data):
    folder = root / "evidence" / task
    if any(p.is_symlink() for p in (root / "evidence", folder)):
        raise ValueError("refusing to write through a symlinked evidence folder")
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / "receipt.json"
    if dest.is_symlink():
        raise ValueError(f"refusing to replace a symlink: {dest}")
    handle, temp = tempfile.mkstemp(dir=folder, prefix=".receipt.", suffix=".tmp")
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
    os.replace(temp, dest)
    return dest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task")
    parser.add_argument("--file", action="append", default=[], help="workspace-relative artifact path")
    parser.add_argument("--url", action="append", default=[], help="live page that must answer")
    parser.add_argument("--expect", default="", help="text the live page must contain")
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not TASK.fullmatch(args.task):
        parser.error("task id: letters, digits, '-' or '_', up to 40 characters")
    if not args.file and not args.url:
        parser.error("give at least one --file or --url")
    root = args.root.resolve()
    checks = [file_check(root, name) for name in args.file]
    checks += [url_check(url, args.expect, args.timeout) for url in args.url]
    ok = all(row["ok"] for row in checks)
    data = {"task": args.task, "ok": ok,
            "checked": datetime.now(timezone.utc).replace(microsecond=0).isoformat(), "checks": checks}
    try:
        dest = write_receipt(root, args.task, data)
    except (OSError, ValueError) as exc:
        print(f"receipt: {exc}", file=sys.stderr)
        return 1
    for row in checks:
        what = row.get("path") or row.get("url")
        detail = row.get("error") or f"{row.get('bytes')} bytes" + (
            f", HTTP {row['status']}" if "status" in row else "")
        print(f"{'ok  ' if row['ok'] else 'FAIL'} {what}: {detail}")
    print(f"{'receipt ok' if ok else 'receipt FAILED'}: {dest.relative_to(root).as_posix()}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
