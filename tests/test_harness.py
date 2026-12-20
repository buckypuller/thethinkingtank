"""Exercise the real runner without model calls or persistent mock research."""
import csv
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from harness.__main__ import ROOT, EPA, STAGES, candidate_text, run


class HarnessTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "trial"

    def state(self):
        return json.loads((self.dest / "status.json").read_text())

    def test_backlog(self):
        for i in range(1, 21):
            self.assertIn("?", candidate_text(str(i)))
        with self.assertRaises(ValueError):
            candidate_text("21")

    def test_reference_grid(self):
        with (ROOT / "projects" / EPA / "sources/ct.csv").open() as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows), 84)
        for i, (table, label, *cells) in enumerate(rows):
            self.assertEqual(table, f"1.{1 + i // 14}")
            self.assertEqual(label, f"{.4 + .2 * (i % 14):.1f}" if i % 14 else "≤0.4")
            self.assertEqual(len(cells), 7)
            values = list(map(int, cells))
            self.assertTrue(all(a < b for a, b in zip(values, values[1:])))
            if i >= 14:
                self.assertTrue(all(a > b for a, b in zip(map(int, rows[i-14][2:]), values)))

    def test_cli_pipeline(self):
        # A subprocess stands in for Codex. No generated material survives this test.
        cli = self.dest.parent / "codex"
        cli.write_text("""#!/usr/bin/env python3
import sys
from pathlib import Path
prompt = sys.stdin.read()
assert 'exec' in sys.argv and '--ephemeral' in sys.argv
assert len(Path('inputs/sources/ct.csv').read_text().splitlines()) == 85
stage = prompt.split('Stage ')[-1].split('.')[0]
if stage == 'review-a':
    assert not Path('inputs/brief.md').exists()
    assert not list(Path('inputs').glob('level-*'))
    assert 'author_marker' not in prompt
if stage == 'review-b':
    assert Path('inputs/review-a/initial-assessment.md').exists()
    assert len(list(Path('inputs').glob('level-*'))) == 3
if stage == 'level-3':
    assert '# Scientific review' in prompt
for name in prompt.split('Required files: ')[1].split('.\\n')[0].split(', ') + ['summary.md']:
    Path('outputs', name).write_text('author_marker' if stage == 'brief' else stage)
""")
        cli.chmod(0o700)
        with patch.dict(os.environ, PATH=str(cli.parent) + os.pathsep + os.environ["PATH"]):
            run(EPA, self.dest)
        self.assertEqual(self.state()["status"], "awaiting-editor")
        self.assertEqual(len(list(self.dest.rglob("outputs.json"))), 6)
        with self.assertRaises(FileExistsError):
            run(EPA, self.dest)

    def test_missing_artifact(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            run(EPA, self.dest, execute=lambda *args: None)
        self.assertEqual(self.state()["status"], "blocked")

    def test_blocker(self):
        def blocked(work, *args):
            (work / "outputs/BLOCKED.md").write_text("Source unavailable")
        with self.assertRaisesRegex(RuntimeError, "Source unavailable"):
            run(EPA, self.dest, execute=blocked)
        self.assertEqual(list(self.state()["stages"]), ["brief"])

    def test_input_change(self):
        def change(work, *args):
            (work / "inputs/candidate.md").write_text("changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            run(EPA, self.dest, execute=change)
