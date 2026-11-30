"""Every text read/write names its encoding.

Python on Windows decodes with the locale code page (cp1252) when none is
given, so a UTF-8 config.yaml with an emoji made `hermes clawlink begin`
crash before it printed the approval link (2026-11-19).
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class EncodingTest(unittest.TestCase):
    def test_text_io_names_an_encoding(self):
        source = (ROOT / "bootstrap.py").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\.read_text\(\s*\)", source), "read_text() without encoding")
        for call in re.findall(r"\.write_text\(([^\n]*)\)", source):
            self.assertIn("encoding=", call, f"write_text without encoding: {call}")
        for block in re.findall(r"subprocess\.run\((.*?)\n\s*\)", source, re.S):
            if "text=True" in block:
                self.assertIn('encoding="utf-8"', block)

    def test_reads_a_utf8_config_with_bom_and_emoji(self):
        import importlib.util
        import tempfile

        spec = importlib.util.spec_from_file_location("bootstrap_under_test", ROOT / "bootstrap.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.yaml"
            # Notepad writes a BOM; the emoji holds byte 0x90, undefined in cp1252.
            config.write_text("\ufeff# \U0001F510 keys\nmcp_servers:\n  clawlink:\n    url: x\n", encoding="utf-8")
            self.assertTrue(module._config_has_clawlink(config))

if __name__ == "__main__":
    unittest.main()
