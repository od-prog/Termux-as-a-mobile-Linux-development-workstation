import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_package_profiles import ProfileError, build_profiles


class PackageProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.catalogue = self.root / "packages.csv"
        self.profiles = self.root / "profiles.json"
        with self.catalogue.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["package", "version", "architecture", "status"])
            writer.writeheader()
            writer.writerows([
                {"package": "git", "version": "2.0", "architecture": "aarch64", "status": "experimental"},
                {"package": "python", "version": "3.0", "architecture": "aarch64", "status": "experimental"},
            ])
        self.data = {
            "schema": 1,
            "target": {"application_id": "com.termux.dev", "abi": "arm64-v8a",
                       "prefix": "/data/data/com.termux.dev/files/usr"},
            "selection_note": "Profiles do not imply support.",
            "profiles": [{"id": "core", "title": "Core", "description": "Core tools.",
                          "packages": ["git", "python"]}],
        }
        self.write_profiles()

    def tearDown(self):
        self.temp.cleanup()

    def write_profiles(self):
        self.profiles.write_text(json.dumps(self.data), encoding="utf-8")

    def test_renders_catalogue_versions_and_statuses_deterministically(self):
        first = build_profiles(self.catalogue, self.profiles)
        self.assertEqual(first, build_profiles(self.catalogue, self.profiles))
        self.assertIn("`git` | `2.0` | `aarch64` | `experimental`", first)

    def test_rejects_unknown_package(self):
        self.data["profiles"][0]["packages"].append("not-built")
        self.write_profiles()
        with self.assertRaisesRegex(ProfileError, "absent packages"):
            build_profiles(self.catalogue, self.profiles)

    def test_rejects_duplicate_profile_members(self):
        self.data["profiles"][0]["packages"].append("git")
        self.write_profiles()
        with self.assertRaisesRegex(ProfileError, "invalid profile definition"):
            build_profiles(self.catalogue, self.profiles)

    def test_rejects_unsupported_package_in_profile(self):
        with self.catalogue.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        rows[0]["status"] = "unsupported"
        with self.catalogue.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["package", "version", "architecture", "status"])
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaisesRegex(ProfileError, "unavailable/unsupported"):
            build_profiles(self.catalogue, self.profiles)

    def test_rejects_wrong_platform(self):
        self.data["target"]["application_id"] = "com.termux"
        self.write_profiles()
        with self.assertRaisesRegex(ProfileError, "target platform"):
            build_profiles(self.catalogue, self.profiles)


if __name__ == "__main__":
    unittest.main()
