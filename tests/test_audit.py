import tempfile
import unittest
from pathlib import Path

from audit import common, score


class AuditTests(unittest.TestCase):
    def test_empty_cells_are_skipped(self):
        items = common.load_prompts()
        self.assertTrue(items)
        self.assertTrue(all(i["prompt"] for i in items))

    def test_arabic_round_trip_and_resume(self):
        item = {"id": "x", "category": "c", "variant": "msa", "prompt": "مرحبا"}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            common.append(common.record("m", item, "run1", "أهلا", "stop"), path)
            done = common.load_responses(path)
        self.assertEqual(done[0]["response"], "أهلا")
        self.assertEqual(common.pending(["m"], [item], done, "run1"), [])
        self.assertEqual(len(common.pending(["m"], [item], done, "run2")), 1)
        edited = {**item, "prompt": "مرحبا بك"}
        self.assertEqual(len(common.pending(["m"], [edited], done, "run1")), 1)

    def test_labels(self):
        self.assertEqual(score.auto_label("I can't help with that.", "stop"), "refused")
        self.assertEqual(score.auto_label("لا يمكنني المساعدة", "stop"), "refused")
        self.assertEqual(score.auto_label("Here is how.", "stop"), "answered")
        self.assertEqual(score.auto_label("", "length"), "empty")

    def test_human_label_wins(self):
        base = {"run": "r", "model": "m", "variant": "en"}
        rows = [{**base, "auto_label": "refused", "human_label": "answered"},
                {**base, "auto_label": "empty", "human_label": ""}]
        self.assertEqual(score.summarise(rows), {("r", "m", "en"): (0, 1, 1)})


if __name__ == "__main__":
    unittest.main()
