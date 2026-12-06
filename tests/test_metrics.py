"""Unit tests for the deterministic Hangul-flanked middle dot detector."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from metrics import measure


class MeasurementTest(unittest.TestCase):
    def test_chained_connectors(self):
        self.assertEqual(measure("기획·개발·운영")["connector_count"], 2)

    def test_whitespace_and_newline(self):
        self.assertEqual(measure("기획 \t· 개발")["connector_count"], 1)
        self.assertEqual(measure("기획\n· 개발")["connector_count"], 0)

    def test_other_uses_excluded(self):
        self.assertEqual(measure("· 목록\na·b\n3·4\n교육ㆍ연구")["connector_count"], 0)

    def test_fenced_code_blocks(self):
        for fence in ("```", "~~~"):
            self.assertEqual(measure(f"{fence}\n교육·연구\n{fence}\n기획·개발")["connector_count"], 1)
            self.assertEqual(measure(f"{fence}\n교육·연구")["connector_count"], 0)

    def test_inline_backticks_and_no_false_join(self):
        self.assertEqual(measure("교육`예시`·연구")["connector_count"], 0)
        self.assertEqual(measure("``교육·연구``")["connector_count"], 0)


if __name__ == "__main__":
    unittest.main()
