import json
from pathlib import Path
import tempfile
import unittest
from tools.build_review import build

class ReviewTests(unittest.TestCase):
    def test_actual_fixture_thresholds(self):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)/"review"
            result=build(folder)
            self.assertEqual([x["count"] for x in result["thresholds"]],[4,3,2,0])
            self.assertEqual(result,json.loads((folder/"review-results.json").read_text()))
            self.assertIn("no live model",(folder/"review.html").read_text())
