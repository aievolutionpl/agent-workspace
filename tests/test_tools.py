import http.server
import subprocess
import sys
import json
import runpy
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "starter" / "tools"


def tool(name):
    return runpy.run_path(str(TOOLS / name))


def run(main, *args):
    out = StringIO()
    with redirect_stdout(out):
        code = main(list(map(str, args)))
    return code, out.getvalue()


class PublishLockTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.main = tool("publish_lock.py")["main"]

    def call(self, *args):
        return run(self.main, "--root", self.root, *args)

    def token(self, out):
        return out.split("token: ")[1].split()[0]

    def test_second_session_is_refused_while_locked(self):
        code, out = self.call("begin", "site", "--live", "v1", "--owner", "codex")
        self.assertEqual(code, 0, out)
        code, out = self.call("begin", "site", "--live", "v1", "--owner", "claude")
        self.assertEqual(code, 2)
        self.assertIn("codex", out)
        self.assertEqual(self.call("finish", "site", "--token", "wrong", "--version", "v2")[0], 4)

    def test_refuses_when_live_changed_since_last_deploy(self):
        _, out = self.call("begin", "site", "--live", "v1", "--owner", "codex")
        self.assertEqual(self.call("finish", "site", "--token", self.token(out), "--version", "v2")[0], 0)
        # Another session published v3 outside the lock; ours still believes v2.
        code, out = self.call("begin", "site", "--live", "v3", "--owner", "claude")
        self.assertEqual(code, 3)
        self.assertIn("'v2'", out)
        self.assertFalse((self.root / ".workspace/locks/site.lock").exists())
        self.assertEqual(self.call("adopt", "site", "--live", "v3", "--reason", "owner checked")[0], 0)
        code, out = self.call("begin", "site", "--live", "v3", "--owner", "claude")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.call("abort", "site", "--token", self.token(out))[0], 0)
        record = json.loads((self.root / ".workspace/deploys/site.json").read_text())
        self.assertEqual(record["version"], "v3")
        self.assertEqual([e["version"] for e in record["history"]], ["v3", "v2"])

    def test_stale_takeover_is_serialized(self):
        _, out_first = self.call("begin", "site", "--live", "v1", "--owner", "codex")
        lock = self.root / ".workspace/locks/site.lock"
        data = json.loads(lock.read_text())
        data["started"] = "2000-01-01T00:00:00+00:00"
        lock.write_text(json.dumps(data))
        mutex = lock.with_suffix(".mutex")
        holder = self.hold(mutex)  # another process is changing this target right now
        code, out = self.call("--wait", "0.2", "begin", "site", "--live", "v1", "--owner", "b", "--break-stale")
        self.assertEqual(code, 2, out)
        self.assertEqual(json.loads(lock.read_text())["owner"], "codex")
        # The original owner cannot finish while the other process holds the mutex either.
        self.assertEqual(self.call("--wait", "0.2", "finish", "site", "--token", self.token(out_first),
                                   "--version", "v2")[0], 2)
        self.assertFalse((self.root / ".workspace/deploys/site.json").exists())
        holder.stdin.close()
        holder.wait(timeout=10)
        code, out = self.call("begin", "site", "--live", "v1", "--owner", "b", "--break-stale")
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(lock.read_text())["owner"], "b")
        # After the takeover the old token is worthless: it cannot overwrite b's deploy.
        self.assertEqual(self.call("finish", "site", "--token", self.token(out_first), "--version", "v2")[0], 4)
        # A fresh lock is never broken, even with --break-stale.
        self.assertEqual(self.call("begin", "site", "--live", "v1", "--owner", "c", "--break-stale")[0], 2)
        self.assertEqual(json.loads(lock.read_text())["owner"], "b")

    def test_adopt_waits_for_publisher_and_leaves_no_lock(self):
        _, out = self.call("begin", "site", "--live", "v1", "--owner", "codex")
        self.assertEqual(self.call("adopt", "site", "--live", "v9", "--reason", "x")[0], 2)
        self.assertEqual(self.call("finish", "site", "--token", self.token(out), "--version", "v2")[0], 0)
        self.assertEqual(self.call("adopt", "site", "--live", "v3", "--reason", "owner checked")[0], 0)
        self.assertFalse((self.root / ".workspace/locks/site.lock").exists())
        record = json.loads((self.root / ".workspace/deploys/site.json").read_text())
        self.assertEqual([e["version"] for e in record["history"]], ["v3", "v2"])

    def hold(self, mutex):
        """Hold the target's OS lock from a separate process until its stdin closes."""
        mutex.parent.mkdir(parents=True, exist_ok=True)
        code = ("import runpy, sys; g = runpy.run_path(sys.argv[1]); "
                "c = g['guard'](g['Path'](sys.argv[2]).with_suffix('.lock'), 5); c.__enter__(); "
                "print('held', flush=True); sys.stdin.read()")
        proc = subprocess.Popen([sys.executable, "-c", code, str(TOOLS / "publish_lock.py"), str(mutex)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.addCleanup(proc.kill)
        self.assertEqual(proc.stdout.readline().strip(), "held")
        return proc

    def test_lock_of_crashed_process_is_released_by_the_os(self):
        mutex = self.root / ".workspace/locks/site.mutex"
        holder = self.hold(mutex)
        self.assertEqual(self.call("--wait", "0.2", "begin", "site", "--live", "v1", "--owner", "a")[0], 2)
        holder.kill()  # no cleanup runs, as in a crash
        holder.wait(timeout=10)
        code, out = self.call("--wait", "2", "begin", "site", "--live", "v1", "--owner", "a")
        self.assertEqual(code, 0, out)

    def test_rejects_unsafe_target_name(self):
        self.assertEqual(self.call("begin", "../x", "--live", "v1", "--owner", "a")[0], 1)


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.main = tool("receipt.py")["main"]

    def test_file_receipt_and_failures(self):
        (self.root / "output/T-1").mkdir(parents=True)
        (self.root / "output/T-1/a.md").write_text("hello", encoding="utf-8")
        code, out = run(self.main, "T-1", "--file", "output/T-1/a.md", "--root", self.root)
        self.assertEqual(code, 0, out)
        data = json.loads((self.root / "evidence/T-1/receipt.json").read_text())
        self.assertTrue(data["ok"])
        self.assertEqual(data["checks"][0]["bytes"], 5)
        code, out = run(self.main, "T-1", "--file", "output/T-1/missing.md", "--root", self.root)
        self.assertEqual(code, 1)
        self.assertFalse(json.loads((self.root / "evidence/T-1/receipt.json").read_text())["ok"])
        code, _ = run(self.main, "T-1", "--file", "../outside.md", "--root", self.root)
        self.assertEqual(code, 1)
        run(self.main, "T-1", "--file", "output/T-1/a.md", "--root", self.root)
        with patch.object(Path, "read_bytes", side_effect=PermissionError(13, "Permission denied")):
            code, out = run(self.main, "T-1", "--file", "output/T-1/a.md", "--root", self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("unreadable", out)
        self.assertFalse(json.loads((self.root / "evidence/T-1/receipt.json").read_text())["ok"])

    def test_live_page_must_answer_with_expected_text(self):
        class Page(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                if self.path == "/short":  # promises 100 bytes, sends 3, closes
                    self.send_response(200)
                    self.send_header("Content-Length", "100")
                    self.end_headers()
                    self.wfile.write(b"cut")
                    self.close_connection = True
                    return
                if self.path == "/cut":  # chunked body that ends early
                    self.send_response(200)
                    self.send_header("Transfer-Encoding", "chunked")
                    self.end_headers()
                    self.wfile.write(b"5\r\nhello\r\n")
                    self.close_connection = True
                    return
                code = 200 if self.path == "/" else 404
                self.send_response(code)
                body = b"Opening hours: 9-17"
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"
        self.assertEqual(run(self.main, "T-2", "--url", base + "/", "--expect", "Opening hours",
                             "--root", self.root)[0], 0)
        self.assertEqual(run(self.main, "T-2", "--url", base + "/", "--expect", "Closed",
                             "--root", self.root)[0], 1)
        self.assertEqual(run(self.main, "T-2", "--url", base + "/gone", "--root", self.root)[0], 1)
        self.assertEqual(run(self.main, "T-2", "--url", "file:///etc/passwd", "--root", self.root)[0], 1)
        # An interrupted response must overwrite an earlier ok receipt with a failed one.
        self.assertEqual(run(self.main, "T-2", "--url", base + "/", "--root", self.root)[0], 0)
        self.assertEqual(run(self.main, "T-2", "--url", base + "/cut", "--root", self.root)[0], 1)
        self.assertFalse(json.loads((self.root / "evidence/T-2/receipt.json").read_text())["ok"])
        self.assertEqual(run(self.main, "T-2", "--url", base + "/", "--root", self.root)[0], 0)
        code, out = run(self.main, "T-2", "--url", base + "/short", "--root", self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("cut off: 3 of 100", out)
        self.assertFalse(json.loads((self.root / "evidence/T-2/receipt.json").read_text())["ok"])


class FactTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "memory").mkdir()
        (self.root / "memory/FACTS.md").write_text("# Facts\n\n- Client: see brain\n", encoding="utf-8")
        self.main = tool("fact.py")["main"]

    def call(self, *args):
        return run(self.main, "--root", self.root, *args)

    def test_one_fact_per_file_with_index_and_replace(self):
        code, out = self.call("add", "Shop opens at 9:00 on weekdays", "--source", "brief.md",
                              "--scope", "hours", "--date", "2030-01-02")
        self.assertEqual(code, 0, out)
        fact = self.root / "memory/facts/shop-opens-at-9-00-on-weekdays.md"
        self.assertIn("source: brief.md", fact.read_text())
        index = (self.root / "memory/FACTS.md").read_text()
        self.assertIn("- Client: see brain", index)  # hand-written lines stay
        self.assertIn("- [Shop opens at 9:00 on weekdays](facts/shop-opens-at-9-00-on-weekdays.md) "
                      "(hours, 2030-01-02)", index)
        self.assertEqual(self.call("check")[0], 0)
        self.assertEqual(self.call("add", "Shop opens at 9:00 on weekdays", "--source", "x",
                                   "--scope", "hours")[0], 1)  # duplicate refused
        code, _ = self.call("add", "Shop opens at 8:30 on weekdays", "--source", "owner call",
                            "--scope", "hours", "--replace", "shop-opens-at-9-00-on-weekdays")
        self.assertEqual(code, 0)
        self.assertFalse(fact.exists())
        index = (self.root / "memory/FACTS.md").read_text()
        self.assertNotIn("9:00", index)
        self.assertEqual(index.count("<!-- facts:start"), 1)

    def test_review_by_date_is_indexed_and_flagged_when_passed(self):
        self.assertEqual(self.call("add", "Price list valid", "--source", "s", "--scope", "pricing",
                                   "--review-by", "2001-01-01", "--date", "2000-06-01")[0], 0)
        self.assertEqual(self.call("add", "Shop sells tea", "--source", "s", "--scope", "range",
                                   "--review-by", "2999-01-01")[0], 0)
        self.assertIn("(pricing, 2000-06-01, review by 2001-01-01)", (self.root / "memory/FACTS.md").read_text())
        gaps = tool("check.py")["proof_gaps"](self.root)
        self.assertEqual([g for g in gaps if "review by" in g],
                         ["memory/facts/price-list-valid.md: review by 2001-01-01 has passed; "
                          "confirm it (fact.py add --replace) or remove it"])
        self.assertEqual(self.call("add", "Bad date", "--source", "s", "--scope", "a", "--review-by", "soon")[0], 1)
        for bad in ("20010101", "2001-W01-1", "2001-02-30"):
            self.assertEqual(self.call("add", f"Bad {bad}", "--source", "s", "--scope", "a", "--review-by", bad)[0], 1)
        (self.root / "memory/facts/folder.md").mkdir()
        try:
            (self.root / "memory/facts/dangling.md").symlink_to(self.root / "missing.md")
        except OSError:
            pass  # Windows without symlink rights: the folder case still runs
        gaps = tool("check.py")["proof_gaps"](self.root)  # must not raise
        self.assertTrue(any("price-list-valid.md: review by" in g for g in gaps))
        long_source = "https://example.org/" + "a" * 700
        self.assertEqual(self.call("add", "Long sourced fact", "--source", long_source, "--scope", "x",
                                   "--review-by", "2001-01-01")[0], 0)
        self.assertTrue(any("long-sourced-fact.md: review by" in g
                            for g in tool("check.py")["proof_gaps"](self.root)))

    def test_rejects_long_or_unsourced_facts_and_detects_drift(self):
        self.assertEqual(self.call("add", "x" * 201, "--source", "s", "--scope", "a")[0], 1)
        self.assertEqual(self.call("add", "Fine", "--source", " ", "--scope", "a")[0], 1)
        (self.root / "memory/facts").mkdir()
        (self.root / "memory/facts/hand-made.md").write_text("# Hand made\n", encoding="utf-8")
        self.assertEqual(self.call("check")[0], 1)
        gaps = tool("check.py")["proof_gaps"](self.root)
        self.assertTrue(any("hand-made.md" in g for g in gaps))
        self.assertEqual(self.call("index")[0], 0)
        self.assertEqual(self.call("check")[0], 0)


class ProofGapTests(unittest.TestCase):
    def test_done_task_needs_pass_and_ok_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "TASKS.md").write_text(
                "| ID | Outcome | Status | Next | Evidence |\n| --- | --- | --- | --- | --- |\n"
                "| A-1 | x | Done | - | - |\n| B-2 | y | Ready | - | - |\n"
                "| C-3 | Handle a \\| b pipes | Done | - | - |\n", encoding="utf-8")
            gaps = tool("check.py")["proof_gaps"](root)
            self.assertEqual(len([g for g in gaps if g.startswith("A-1")]), 2)
            self.assertFalse(any(g.startswith("B-2") for g in gaps))
            self.assertEqual(len([g for g in gaps if g.startswith("C-3")]), 2)  # escaped pipe kept in cell
            (root / "evidence/A-1").mkdir(parents=True)
            (root / "evidence/A-1/verify.md").write_text("pass\n", encoding="utf-8")
            (root / "evidence/A-1/receipt.json").write_text('{"ok": true}', encoding="utf-8")
            gaps = tool("check.py")["proof_gaps"](root)
            self.assertFalse(any(g.startswith("A-1") for g in gaps))
            # A receipt only proves the bytes it hashed: editing the file afterwards reopens the gap.
            (root / "output/A-1").mkdir(parents=True)
            artifact = root / "output/A-1/page.html"
            artifact.write_text("v1", encoding="utf-8")
            run(tool("receipt.py")["main"], "A-1", "--file", "output/A-1/page.html", "--root", root)
            self.assertFalse(any(g.startswith("A-1") for g in tool("check.py")["proof_gaps"](root)))
            artifact.write_text("v2", encoding="utf-8")
            self.assertIn("A-1: output/A-1/page.html changed after its receipt; check it again and rerun "
                          "tools/receipt.py", tool("check.py")["proof_gaps"](root))
            artifact.unlink()
            self.assertTrue(any("disappeared" in g for g in tool("check.py")["proof_gaps"](root)))


if __name__ == "__main__":
    unittest.main()
