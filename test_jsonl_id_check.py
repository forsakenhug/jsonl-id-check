import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CLI = Path(__file__).with_name("jsonl_id_check.py")

class CheckTests(unittest.TestCase):
    def run_check(self, lines, *options):
        with TemporaryDirectory() as parent:
            source = Path(parent) / "cases.jsonl"
            raw = lines.encode("utf-8")
            source.write_bytes(raw)
            result = subprocess.run([sys.executable, str(CLI), str(source), *options],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(source.read_bytes(), raw)
        return result

    def test_two_later_rows_point_to_the_first_line(self):
        run = self.run_check('{"id":"Q-1"}\n\n{"id":"q-1"}\n{"id":"Q-1"}\n', "--ignore-case")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout), [
            {"id": "q-1", "first_line": 1, "duplicate_line": 3},
            {"id": "Q-1", "first_line": 1, "duplicate_line": 4}])

    def test_default_is_case_sensitive(self):
        run = self.run_check('{"id":"a"}\n{"id":"A"}\n')
        self.assertEqual((run.returncode, json.loads(run.stdout)), (0, []))

    def test_custom_field_and_windows_line_endings(self):
        run = self.run_check('\ufeff{"key":"a"}\r\n\r\n{"key":"a"}\r\n', "--field", "key")
        self.assertEqual(json.loads(run.stdout), [{"id": "a", "first_line": 1, "duplicate_line": 3}])

    def test_interleaved_first_locations(self):
        run = self.run_check('{"id":"a"}\n{"id":"b"}\n{"id":"b"}\n{"id":"a"}\n')
        self.assertEqual([row["first_line"] for row in json.loads(run.stdout)], [2, 1])

    def test_bad_json_is_reported_at_actual_line(self):
        run = self.run_check('{"id":"a"}\n\n{\n')
        self.assertEqual((run.returncode, run.stdout), (2, ""))
        self.assertIn("line 3:", run.stderr)

    def test_missing_and_invalid_ids_are_not_conflated(self):
        for data in ("{}", '{"id":null}', '{"id":" "}', "[]"):
            with self.subTest(data=data):
                self.assertEqual(self.run_check(data).returncode, 2)

    def test_duplicate_object_key_is_rejected(self):
        run = self.run_check('{"id":"a","id":"b"}\n')
        self.assertEqual(run.returncode, 2)
        self.assertIn("duplicate JSON object key", run.stderr)

if __name__ == "__main__":
    unittest.main()
