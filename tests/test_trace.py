import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts.trace import trace, render

ROOT = Path("examples").resolve()


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.events = json.loads((ROOT/"events.json").read_text())

    def snapshot(self, day):
        return trace(self.events, ROOT, date(2026, 4, day))[0]

    def test_proposal_is_not_a_decision(self):
        self.assertEqual(self.snapshot(2), {"P1":"proposed","D1":"current","Q1":"open"})

    def test_conflicting_sources(self):
        self.assertEqual(self.snapshot(8)["D2"], "disputed")
        self.assertEqual(self.snapshot(12)["D2"], "current")

    def test_questions_and_rejection(self):
        states = self.snapshot(8)
        self.assertEqual((states["Q1"],states["Q2"],states["P1"]), ("answered","open","rejected"))

    def test_replacement_and_withdrawal(self):
        states = self.snapshot(12)
        self.assertEqual((states["D1"],states["D4"],states["D3"]), ("superseded","current","withdrawn"))

    def test_no_future_evidence(self):
        states, history = trace(self.events, ROOT, date(2026,4,8))
        self.assertNotIn("adr-02",render(states,history,ROOT,None))
        self.assertEqual(len(history), 9)

    def test_samples(self):
        for filename, cutoff in [("register.md",None),("april-08.md",date(2026,4,8))]:
            result = render(*trace(self.events,ROOT,cutoff),ROOT,cutoff)
            self.assertEqual(result.strip(), (ROOT/filename).read_text(encoding="utf8").strip())

    def test_source_drift(self):
        self.events[0]["line"] = 4
        with self.assertRaisesRegex(ValueError,"Evidence mismatch"):
            self.snapshot(12)

    def test_unknown_owner(self):
        self.events[1]["owner"] = "Maya"
        with self.assertRaisesRegex(ValueError,"owner"):
            self.snapshot(12)

    def test_duplicate_id(self):
        self.events[1]["id"] = "P1"
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.snapshot(12)

    def test_invalid_target(self):
        for target in ("missing", "D1", "Q1", "P1"):
            self.events[-1]["target"] = target
            with self.subTest(target=target), self.assertRaisesRegex(ValueError,"target"):
                self.snapshot(12)

    def test_chronology(self):
        self.events[0]["date"] = "2026-04-03"
        with self.assertRaisesRegex(ValueError,"chronological"):
            self.snapshot(12)

    def test_escape_path(self):
        self.events[0]["source"] = "../README.md"
        with self.assertRaisesRegex(ValueError,"local"):
            self.snapshot(12)

    def test_adopt_and_multiline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/"review notes.txt").write_text("Proposal A\nAdopt A\nOwner Jo\n")
            events = [dict(id="P",date="2026-01-01",kind="proposal",summary="A",
                           source="review notes.txt",line=1,quote="Proposal A"),
                      dict(id="D",date="2026-01-02",kind="adopt",summary="A",target="P",
                           source="review notes.txt",line=2,quote="Adopt A\nOwner Jo",owner="Jo")]
            states, history = trace(events,root)
            self.assertEqual(states,{"P":"adopted","D":"current"})
            self.assertIn("review%20notes.txt#L2-L3",render(states,history,root,None))

