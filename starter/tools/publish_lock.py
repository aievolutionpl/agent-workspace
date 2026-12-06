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
4 bad token. Every change to a target runs under a short per-target OS file lock, so begin, finish,
abort, adopt and stale takeovers can never interleave. Standard library only.
State lives in .workspace/locks/ and .workspace/deploys/.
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
import time
from contextlib import contextmanager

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


class Busy(Exception):
    """Another session is changing this target right now."""


def _try_lock(fd):
    """Non-blocking exclusive OS lock. The kernel drops it when the process ends, even on a crash."""
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fd):
    if os.name == "nt":
        import msvcrt
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_UN)


@contextmanager
def guard(lock, wait):
    """Serialize every change to one target: begin, finish, abort, adopt and takeover.

    Uses an OS file lock on <target>.mutex, held for milliseconds while state files are read and
    written, never during the deploy itself. The file is never deleted, so there is no stale
    mutex to reclaim: if a process dies, the operating system releases its lock.
    """
    mutex = lock.with_suffix(".mutex")
    if mutex.is_symlink():
        raise ValueError(f"refusing to lock through a symlink: {mutex}")
    fd = os.open(mutex, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        deadline = time.monotonic() + wait
        while not _try_lock(fd):
            if time.monotonic() >= deadline:
                raise Busy(f"another session is changing {lock.stem}; retry in a moment")
            time.sleep(0.05)
        try:
            yield
        finally:
            _unlock(fd)
    finally:
        os.close(fd)


def begin(root, target, live, owner, stale_minutes, break_stale, wait):
    lock, record = paths(root, target)
    lock.parent.mkdir(parents=True, exist_ok=True)
    with guard(lock, wait):
        if lock.exists() or lock.is_symlink():
            if not break_stale:
                print(f"refused: {target} is being published by {holder(lock)}. Wait, or after "
                      f"{stale_minutes} min ask a human before --break-stale.")
                return 2
            if not stale(lock, stale_minutes):
                print(f"refused: the lock is held by {holder(lock)} and is not stale")
                return 2
            print(f"breaking stale lock held by {holder(lock)}")
            lock.unlink()
        known = (read_json(record, {}) or {}).get("version")
        if known is not None and known != live:
            print(f"refused: live version of {target} is {live!r}, last recorded deploy was {known!r}. "
                  "Someone published in between. Pull their change, rebuild, then retry; "
                  "or have a human run 'adopt' after checking the live site.")
            return 3
        token = secrets.token_hex(8)
        data = {"owner": owner, "token": token, "started": now().isoformat(),
                "host": socket.gethostname(), "pid": os.getpid(), "live": live}
        with lock.open("x", encoding="utf-8") as stream:  # still exclusive, as a second guard
            json.dump(data, stream, indent=2, sort_keys=True)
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


def record_version(record, version, owner, evidence):
    data = read_json(record, {}) or {}
    entry = {"version": version, "previous": data.get("version"), "owner": owner,
             "finished": now().isoformat(), "evidence": evidence or ""}
    data.update(version=version, updated=entry["finished"],
                history=([entry] + data.get("history", []))[:HISTORY])
    write_json(record, data)


def finish(root, target, token, version, evidence, wait):
    lock, record = paths(root, target)
    with guard(lock, wait):
        if not owned(lock, token, target):
            return 4
        record_version(record, version, read_json(lock, {}).get("owner"), evidence)
        lock.unlink()
    print(f"recorded {target} = {version!r} and released the lock")
    return 0


def abort(root, target, token, wait):
    lock, _ = paths(root, target)
    with guard(lock, wait):
        if not owned(lock, token, target):
            return 4
        lock.unlink()
    print(f"released {target} without recording a deploy")
    return 0


def adopt(root, target, live, reason, wait):
    lock, record = paths(root, target)
    lock.parent.mkdir(parents=True, exist_ok=True)
    with guard(lock, wait):
        if lock.exists():
            print(f"refused: {target} is locked by {holder(lock)}")
            return 2
        record_version(record, live, "adopted", reason)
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
    parser.add_argument("--wait", type=float, default=5.0, help="seconds to wait for a busy target")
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
            return begin(root, args.target, args.live, args.owner, args.stale_minutes, args.break_stale, args.wait)
        if args.command == "finish":
            return finish(root, args.target, args.token, args.version, args.evidence, args.wait)
        if args.command == "abort":
            return abort(root, args.target, args.token, args.wait)
        if args.command == "adopt":
            return adopt(root, args.target, args.live, args.reason, args.wait)
        return status(root, args.target)
    except Busy as exc:
        print(f"refused: {exc}")
        return 2
    except (OSError, ValueError) as exc:
        print(f"publish_lock: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
