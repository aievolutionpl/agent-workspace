"""Walk-test helper: broken links, missing contract inputs, oversized routing files, task verdicts,
done tasks without proof and fact files missing from the index.

    python3 tools/check.py            (run from the workspace root or anywhere inside it)

Exit 1 when a relative link, an @import or a contract input does not resolve. Sizes, verdicts
and proof gaps are reported, never fatal. A task marked done in TASKS.md needs line 1 of
evidence/<id>/verify.md to say pass and evidence/<id>/receipt.json (tools/receipt.py) to be ok. Standard library only; reads files, never writes.
Inspired by the walk test of Interpretable Context Methodology (arXiv:2603.16021).
"""
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".workspace", "local", "node_modules", ".venv", "__pycache__"}
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMPORT = re.compile(r"^@(\S+\.md)\s*$", re.M)
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)
BACKTICK = re.compile(r"`([^`\s]+)`")
PLACEHOLDER = re.compile(r"[<>{}*]")
ROUTING_LIMITS = {"AGENTS.md": 80, "CLAUDE.md": 10, "GEMINI.md": 10, "ACTIVE_CONTEXT.md": 40}
CONTRACT_CHARS = 4000  # about 1,000 tokens; a contract routes, references hold the detail
VERDICT = re.compile(r"(pass|fail|blocked)\b", re.I)
DONE = {"done", "complete", "completed", "shipped", "zrobione", "gotowe", "ukonczone", "ukończone"}
TASK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}")


def markdown_files(root):
    for directory, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            if name.endswith(".md"):
                path = Path(directory, name)
                if not path.is_symlink() and path.is_file():
                    yield path


def resolves(base, target, root):
    dest = (base / target).resolve()
    return dest.exists() and dest.is_relative_to(root)


def inputs_section(text):
    match = re.search(r"^## Inputs\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def done_tasks(root):
    """Task IDs whose Status column in TASKS.md says done."""
    board = root / "TASKS.md"
    if board.is_symlink() or not board.is_file():
        return []
    found, status = [], None
    for line in board.read_text(encoding="utf-8", errors="replace").splitlines():
        row = re.sub(r"^\||(?<!\\)\|$", "", line.strip())
        cells = [c.strip().strip("*`") for c in re.split(r"(?<!\\)\|", row)]  # keep escaped \| in cells
        if not line.lstrip().startswith("|") or len(cells) < 2:
            status = None
            continue
        lowered = [c.lower() for c in cells]
        if "status" in lowered and "id" in lowered:
            status, ident = lowered.index("status"), lowered.index("id")
            continue
        if status is None or status >= len(cells) or set(cells[0]) <= set("-: "):
            continue
        if cells[status].lower() in DONE and TASK_ID.fullmatch(cells[ident]):
            found.append(cells[ident])
    return found


def proof_gaps(root):
    gaps = []
    for task in done_tasks(root):
        folder = root / "evidence" / task
        if folder.is_symlink() or (root / "evidence").is_symlink():
            gaps.append(f"{task}: evidence folder is a symlink")
            continue
        verify, receipt = folder / "verify.md", folder / "receipt.json"
        first = verify.read_text(encoding="utf-8", errors="replace").strip().splitlines()[:1] \
            if verify.is_file() and not verify.is_symlink() else []
        if not first or not first[0].lower().startswith("pass"):
            gaps.append(f"{task}: marked done but verify.md line 1 is not pass")
        try:
            ok = receipt.is_file() and not receipt.is_symlink() and json.loads(receipt.read_text("utf-8"))["ok"] is True
        except (ValueError, KeyError, TypeError):
            ok = False
        if not ok:
            gaps.append(f"{task}: marked done without an ok receipt (python3 tools/receipt.py {task} --file ...)")
    facts = root / "memory" / "facts"
    index = root / "memory" / "FACTS.md"
    if facts.is_dir() and not facts.is_symlink():
        listed = index.read_text(encoding="utf-8", errors="replace") if index.is_file() else ""
        for path in sorted(facts.glob("*.md")):
            if f"(facts/{path.name})" not in listed:
                gaps.append(f"memory/facts/{path.name}: not in the FACTS.md index (python3 tools/fact.py index)")
    return gaps


def check(root):
    broken, sizes, verdicts = [], [], []
    for path in markdown_files(root):
        rel = path.relative_to(root).as_posix()
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = FENCE.sub("", raw)
        for ref in LINK.findall(text) + IMPORT.findall(text):
            url = urlsplit(ref)
            if url.scheme or url.netloc or not url.path or PLACEHOLDER.search(url.path):
                continue
            if not resolves(path.parent, unquote(url.path), root):
                broken.append(f"{rel}: link {ref}")
        if path.name == "CONTEXT.md" and not rel.startswith("templates/"):
            for line in inputs_section(text).splitlines():
                if not line.lstrip().startswith("-"):
                    continue
                for ref in BACKTICK.findall(line):
                    if PLACEHOLDER.search(ref) or "/" not in ref and "." not in ref:
                        continue
                    here = resolves(path.parent, ref, root) or resolves(root, ref, root)
                    # This run's working input may not exist yet; its folder must.
                    parent = resolves(path.parent, str(Path(ref).parent), root) or \
                        resolves(root, str(Path(ref).parent), root)
                    if not here and ("reference" in line.lower() or not parent):
                        broken.append(f"{rel}: input {ref}")
            if len(raw) > CONTRACT_CHARS:
                sizes.append(f"{rel}: {len(raw)} chars; move detail into a reference file")
        limit = ROUTING_LIMITS.get(rel)
        if limit and raw.count("\n") > limit:
            sizes.append(f"{rel}: {raw.count(chr(10))} lines (aim for {limit}); routing files point, they don't hold content")
    for path in sorted(root.glob("evidence/*/verify.md")):
        if any(part.is_symlink() for part in (path, path.parent, path.parent.parent)) or not path.is_file():
            continue
        first = path.read_text(encoding="utf-8", errors="replace").strip().splitlines()[:1]
        match = VERDICT.match(first[0]) if first else None
        verdicts.append(f"{path.parent.name}: {first[0] if match else 'no verdict on line 1'}")
    return broken, sizes, verdicts, proof_gaps(root)


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
    broken, sizes, verdicts, gaps = check(root)
    for title, rows in (("Broken links or inputs", broken), ("Size warnings", sizes), ("Task verdicts", verdicts),
                        ("Proof gaps", gaps)):
        if rows:
            print(f"{title}:")
            print("\n".join(f"  {row}" for row in rows))
    if not broken:
        print("Walk test helper: every link and contract input resolves.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
