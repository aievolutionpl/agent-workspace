import http.server
import json
import runpy
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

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

    def test_live_page_must_answer_with_expected_text(self):
        class Page(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                code = 200 if self.path == "/" else 404
                self.send_response(code)
                self.end_headers()
                self.wfile.write(b"Opening hours: 9-17")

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
                "| A-1 | x | Done | - | - |\n| B-2 | y | Ready | - | - |\n", encoding="utf-8")
            gaps = tool("check.py")["proof_gaps"](root)
            self.assertEqual(len([g for g in gaps if g.startswith("A-1")]), 2)
            self.assertFalse(any(g.startswith("B-2") for g in gaps))
            (root / "evidence/A-1").mkdir(parents=True)
            (root / "evidence/A-1/verify.md").write_text("pass\n", encoding="utf-8")
            (root / "evidence/A-1/receipt.json").write_text('{"ok": true}', encoding="utf-8")
            self.assertEqual(tool("check.py")["proof_gaps"](root), [])


if __name__ == "__main__":
    unittest.main()
