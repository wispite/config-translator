import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAIN_FILE = PROJECT_ROOT / "src" / "main.py"

class CLITests(unittest.TestCase):

    def test_successful_translation(self):
        with tempfile.TemporaryDirectory() as temp:
            input_file = Path(temp) / "input.conf"
            output_file = Path(temp) / "output.toml"

            input_file.write_text(
                "10 -> port; @{port} -> server;",
                encoding="utf-8"
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(MAIN_FILE),
                    "-i", str(input_file),
                    "-o", str(output_file)
                ],
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0)
            self.assertTrue(output_file.exists())
            self.assertEqual(
                output_file.read_text(encoding="utf-8"),
                "port = 10\nserver = 10\n"
            )

    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as temp:
            input_file = Path(temp) / "missing.conf"
            output_file = Path(temp) / "output.toml"

            result = subprocess.run(
                [
                    sys.executable,
                    str(MAIN_FILE),
                    "-i", str(input_file),
                    "-o", str(output_file)
                ],
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("does not exist", result.stdout)

    def test_invalid_configuration(self):
        with tempfile.TemporaryDirectory() as temp:
            input_file = Path(temp) / "input.conf"
            output_file = Path(temp) / "output.toml"

            input_file.write_text(
                "@{unknown} -> result;",
                encoding="utf-8"
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(MAIN_FILE),
                    "-i", str(input_file),
                    "-o", str(output_file)
                ],
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("Undefined constant", result.stdout)
            self.assertFalse(output_file.exists())

if __name__ == "__main__":
    unittest.main()
