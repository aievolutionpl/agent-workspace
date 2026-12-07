import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("bootstrap",HERE/"bootstrap.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class StarterTests(unittest.TestCase):
    def test_team_contract(self):
        team=json.loads((HERE/"team.json").read_text())
        ids=[a["id"] for a in team["agents"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertIn(team["primary"],ids)
        for a in team["agents"]:
            self.assertTrue((HERE/"agents"/(a["id"]+".md")).is_file())
            self.assertTrue((HERE/"skills"/a["skill"]/"SKILL.md").is_file())
    def test_dry_run_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"company"
            first=module.scaffold(root,True)
            self.assertFalse(root.exists())
            self.assertTrue(first["created"])
            module.scaffold(root)
            target=root/"memory/FACTS.md"
            target.write_text("owner fact",encoding="utf-8")
            again=module.scaffold(root)
            self.assertEqual(again["created"],[])
            self.assertEqual(target.read_text(),"owner fact")
            self.assertEqual(json.loads((root/"registry.json").read_text())["mobile"],"pending")
    def test_no_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"company"
            root.mkdir()
            try:
                (root/"memory").symlink_to(Path(tmp),target_is_directory=True)
            except OSError:
                self.skipTest("symlinks unavailable")
            with self.assertRaises(ValueError):
                module.scaffold(root)

if __name__=="__main__":
    unittest.main()
