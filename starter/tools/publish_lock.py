"""One publisher at a time, and never over someone else's deploy.

    python3 tools/publish_lock.py begin <target> --live <version> --owner <agent>
    # ... run your own publish or deploy command ...
    python3 tools/publish_lock.py finish <target> --token <token> --version <new-version>
    python3 tools/publish_lock.py abort <target> --token <token>
    python3 tools/publish_lock.py adopt <target> --live <version> --reason "<who checked what>"
    python3 tools/publish_lock.py status [<target>]

`begin` takes an exclusive lock for the target and refuses when another session holds it,
or when the live version you read from the destination is not the one recorded by the last
`finish`: someone published in between, so your copy may be stale. Read the live version
yourself (a deploy id, commit, ETag or version string the destination reports); this tool
never contacts the network and never publishes anything. `adopt` records a live version a
human has reviewed, to clear a refusal. Exit codes: 0 ok, 1 usage, 2 locked, 3 live changed,
4 bad token. Standard library only. State lives in .workspace/locks/ and .workspace/deploys/.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
HISTORY = 20


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def paths(root, target):
    if not NAME.fullmatch(target):
        raise ValueError("target: lowercase letters, digits, dot, dash or underscore (max 64)")
    state = root / ".workspace"
    for part in (state, state / "locks", state / "deploys"):
        if part.is_symlink():
            raise ValueError(f"refusing to use a symlinked state folder: {part}")
    return state / "locks" / f"{target}.lock", state / "deploys" / f"{target}.json"


def read_json(path, default=None):
    if path.is_symlink():
        raise ValueError(f"refusing to read through a symlink: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except ValueError as exc:
        raise ValueError(f"unreadable {path}; inspect it by hand") from exc


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.write("\n")
        os.replace(temp, path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def holder(lock):
    data = read_json(lock, {}) or {}
    return f"{data.get('owner', '?')} since {data.get('started', '?')} on {data.get('host', '?')}"


def stale(lock, minutes):
    started = (read_json(lock, {}) or {}).get("started", "")
    try:
        return now() - datetime.fromisoformat(started) > timedelta(minutes=minutes)
    except ValueError:
        return True


def take_over(lock, stale_minutes):
    """Remove a stale lock, serialized so a takeover never deletes a lock someone just acquired."""
    mutex = lock.with_suffix(".takeover")
    try:
        with mutex.open("x", encoding="utf-8") as stream:
            stream.write(now().isoformat())
    except FileExistsError:
        print(f"refused: another session is taking over this lock ({mutex.name}). "
              "If no one is, a human can delete that file.")
        return False
    try:
        seen = (read_json(lock, {}) or {}).get("token")
        if not stale(lock, stale_minutes):
            print(f"refused: the lock is held by {holder(lock)} and is not stale")
            return False
        tomb = lock.with_name(f".{lock.name}.{secrets.token_hex(4)}.old")
        try:
            os.replace(lock, tomb)  # atomic: we now hold whatever lock was there
        except FileNotFoundError:
            return True  # its owner released it in the meantime
        if (read_json(tomb, {}) or {}).get("token") != seen:
            # A fresh lock replaced the stale one after our check: put it back and step aside.
            try:
                os.link(tomb, lock)
            except OSError:
                pass
            tomb.unlink()
            print("refused: the lock changed hands during takeover; retry 'begin' without --break-stale")
            return False
        print(f"breaking stale lock held by {holder(tomb)}")
        tomb.unlink()
        return True
    finally:
        mutex.unlink(missing_ok=True)


def begin(root, target, live, owner, stale_minutes, break_stale):
    lock, record = paths(root, target)
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.exists() or lock.is_symlink():
        if not break_stale:
            print(f"refused: {target} is being published by {holder(lock)}. Wait, or after "
                  f"{stale_minutes} min ask a human before --break-stale.")
            return 2
        if not take_over(lock, stale_minutes):
            return 2
    token = secrets.token_hex(8)
    data = {"owner": owner, "token": token, "started": now().isoformat(),
            "host": socket.gethostname(), "pid": os.getpid(), "live": live}
    try:
        with lock.open("x", encoding="utf-8") as stream:  # exclusive create: one winner
            json.dump(data, stream, indent=2, sort_keys=True)
    except FileExistsError:
        print(f"refused: {target} was locked a moment ago by {holder(lock)}")
        return 2
    known = (read_json(record, {}) or {}).get("version")
    if known is not None and known != live:
        lock.unlink()
        print(f"refused: live version of {target} is {live!r}, last recorded deploy was {known!r}. "
              "Someone published in between. Pull their change, rebuild, then retry; "
              "or have a human run 'adopt' after checking the live site.")
        return 3
    print(f"locked {target} for {owner}" + ("" if known else " (first deploy recorded here)"))
    print(f"token: {token}")
    return 0


def owned(lock, token, target):
    if not lock.exists():
        print(f"refused: no lock is held for {target}")
        return False
    if (read_json(lock, {}) or {}).get("token") != token:
        print(f"refused: token does not match the lock held by {holder(lock)}")
        return False
    return True


def finish(root, target, token, version, evidence):
    lock, record = paths(root, target)
    if not owned(lock, token, target):
        return 4
    held = read_json(lock, {})
    data = read_json(record, {}) or {}
    entry = {"version": version, "previous": data.get("version"), "owner": held.get("owner"),
             "finished": now().isoformat(), "evidence": evidence or ""}
    data.update(version=version, updated=entry["finished"],
                history=([entry] + data.get("history", []))[:HISTORY])
    write_json(record, data)
    lock.unlink()
    print(f"recorded {target} = {version!r} and released the lock")
    return 0


def abort(root, target, token):
    lock, _ = paths(root, target)
    if not owned(lock, token, target):
        return 4
    lock.unlink()
    print(f"released {target} without recording a deploy")
    return 0


def adopt(root, target, live, reason):
    lock, record = paths(root, target)
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:  # hold the same exclusive lock as a publisher for the whole adoption
        with lock.open("x", encoding="utf-8") as stream:
            json.dump({"owner": "adopt", "token": secrets.token_hex(8), "started": now().isoformat(),
                       "host": socket.gethostname(), "pid": os.getpid()}, stream)
    except FileExistsError:
        print(f"refused: {target} is locked by {holder(lock)}")
        return 2
    try:
        data = read_json(record, {}) or {}
        entry = {"version": live, "previous": data.get("version"), "owner": "adopted",
                 "finished": now().isoformat(), "evidence": reason}
        data.update(version=live, updated=entry["finished"],
                    history=([entry] + data.get("history", []))[:HISTORY])
        write_json(record, data)
    finally:
        lock.unlink(missing_ok=True)
    print(f"adopted {target} = {live!r}")
    return 0


def status(root, target):
    folder = root / ".workspace" / "deploys"
    names = [target] if target else sorted(
        {p.stem for p in folder.glob("*.json")} | {p.stem for p in (root / ".workspace" / "locks").glob("*.lock")})
    if not names:
        print("no publish targets recorded yet")
    for name in names:
        lock, record = paths(root, name)
        known = (read_json(record, {}) or {}).get("version", "none")
        state = f"locked by {holder(lock)}" if lock.exists() else "free"
        print(f"{name}: last deploy {known!r}, {state}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    b = commands.add_parser("begin")
    b.add_argument("target")
    b.add_argument("--live", required=True, help="version the destination reports right now")
    b.add_argument("--owner", required=True, help="agent or person publishing")
    b.add_argument("--stale-minutes", type=int, default=30)
    b.add_argument("--break-stale", action="store_true", help="take over a lock older than --stale-minutes")
    f = commands.add_parser("finish")
    f.add_argument("target")
    f.add_argument("--token", required=True)
    f.add_argument("--version", required=True, help="version the destination reports after your deploy")
    f.add_argument("--evidence", default="", help="path to the receipt or verify note")
    a = commands.add_parser("abort")
    a.add_argument("target")
    a.add_argument("--token", required=True)
    d = commands.add_parser("adopt")
    d.add_argument("target")
    d.add_argument("--live", required=True)
    d.add_argument("--reason", required=True)
    s = commands.add_parser("status")
    s.add_argument("target", nargs="?")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "begin":
            return begin(root, args.target, args.live, args.owner, args.stale_minutes, args.break_stale)
        if args.command == "finish":
            return finish(root, args.target, args.token, args.version, args.evidence)
        if args.command == "abort":
            return abort(root, args.target, args.token)
        if args.command == "adopt":
            return adopt(root, args.target, args.live, args.reason)
        return status(root, args.target)
    except (OSError, ValueError) as exc:
        print(f"publish_lock: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
