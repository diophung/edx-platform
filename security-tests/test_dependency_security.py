"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def locked(path, package):
    entries = json.loads((ROOT / path).read_text(encoding="utf-8"))["packages"]
    entry = entries["node_modules/" + package]
    if not entry.get("integrity", "").startswith("sha512-"):
        raise ValueError(f"Missing integrity for {package}")
    return [entry["version"]]


def pins(path, package):
    text = (ROOT / path).read_text(encoding="utf-8")
    pattern = rf"^\s*{re.escape(package)}\s*==\s*([^\s#;]+)"
    return re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)


class DependencySecurity(unittest.TestCase):
    def test_npm8_lockfile_header(self):
        text = (ROOT / "package-lock.json").read_text()
        self.assertEqual(json.loads(text)["lockfileVersion"], 2)
        # The shared CI workflow checks the header using a literal line match.
        self.assertIn('  "lockfileVersion": 2,', text.splitlines()[:8])

    def test_requests(self):
        values = pins("scripts/xblock/requirements.txt", "requests")
        self.assertTrue(values, "Missing requests")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.32.3"))

    def test_certifi(self):
        values = pins("scripts/xblock/requirements.txt", "certifi")
        self.assertTrue(values, "Missing certifi")
        for value in values:
            self.assertGreaterEqual(version(value), version("2024.8.30"))

    def test_joblib(self):
        values = pins("requirements/edx/testing.txt", "joblib")
        self.assertTrue(values, "Missing joblib")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.2.0"))

    def test_jquery(self):
        values = locked("package-lock.json", "jquery")
        self.assertTrue(values, "Missing jquery")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.5.0"))

    def test_karma(self):
        values = locked("package-lock.json", "karma")
        self.assertTrue(values, "Missing karma")
        for value in values:
            self.assertGreaterEqual(version(value), version("6.3.16"))

    def test_underscore(self):
        values = locked("package-lock.json", "underscore")
        self.assertTrue(values, "Missing underscore")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.12.1"))

    def test_word_wrap(self):
        values = locked("package-lock.json", "word-wrap")
        self.assertTrue(values, "Missing word-wrap")
        for value in values:
            self.assertGreaterEqual(version(value), version("1.2.4"))

    def test_moment(self):
        values = locked("package-lock.json", "moment")
        self.assertTrue(values, "Missing moment")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.29.4"))

    def test_moment_timezone(self):
        values = locked("package-lock.json", "moment-timezone")
        self.assertTrue(values, "Missing moment-timezone")
        for value in values:
            self.assertGreaterEqual(version(value), version("0.5.37"))

    def test_node_sass_stays_removed(self):
        entries = json.loads((ROOT / "package-lock.json").read_text())["packages"]
        self.assertFalse(any(k.endswith("node_modules/node-sass") for k in entries))


if __name__ == "__main__":
    unittest.main()
