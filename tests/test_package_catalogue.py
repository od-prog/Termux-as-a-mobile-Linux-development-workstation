import json
import tempfile
import unittest
from pathlib import Path

from scripts.generate_package_catalogue import (
    CatalogueError,
    build_catalogue,
    load_classification,
    read_json,
)

PREFIX = "/data/data/com.termux.dev/files/usr"


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class PackageCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.evidence = self.root / "evidence"
        self.metadata_path = self.root / "source-evidence.json"
        self.classification_path = self.root / "classification.json"
        self.metadata = {
            "schema": 1, "app_repository": "od-prog/termux-app",
            "app_commit": "c" * 40, "package_build_run_id": "12345",
            "package_archive_artifact_sha256": "sha256:" + "a" * 64,
            "package_evidence_artifact_sha256": "sha256:" + "b" * 64,
            "source_repository": "termux/termux-packages", "source_ref": "d" * 40,
            "prefix": PREFIX, "architecture": "aarch64",
            "package_count": 1, "device_test_run_id": "67890",
        }
        self.record = {
            "schema": 1, "deb": "demo_1.0_aarch64.deb", "sha256": "e" * 64,
            "size_bytes": 123, "package": "demo", "version": "1.0",
            "architecture": "aarch64", "source_package": "demo", "depends": "libc",
            "pre_depends": "", "prefix": PREFIX, "source_ref": self.metadata["source_ref"],
            "commit": self.metadata["app_commit"], "run_id": "12345", "run_attempt": "1",
            "audit_report": "demo.json", "audit_result": "PASS", "build_origin": "built",
        }
        self.audit = {
            "package": "demo", "version": "1.0", "architecture": "aarch64",
            "deb": self.record["deb"], "result": "PASS",
            "official_prefix_occurrences": 0, "payload_root": PREFIX.lstrip("/"),
        }
        write_json(self.evidence / "provenance/demo.json", self.record)
        write_json(self.evidence / "audits/demo.json", self.audit)
        write_json(self.evidence / "package-set-audit.json", {
            "schema": 1, "prefix": PREFIX.lstrip("/"), "expected_architecture": "aarch64",
            "result": "PASS", "package_count": 1, "audited_package_count": 1,
            "unresolved_dependencies": [], "packages": ["demo"],
        })
        (self.evidence / "SHA256SUMS").write_text(
            f"{self.record['sha256']}  {self.record['deb']}\n", encoding="utf-8"
        )
        write_json(self.metadata_path, self.metadata)
        self.set_classification({"schema": 1, "default_status": "experimental", "overrides": {}})

    def tearDown(self):
        self.temp.cleanup()

    def set_classification(self, value):
        write_json(self.classification_path, value)

    def test_generates_deterministic_experimental_catalogue(self):
        first = build_catalogue(self.evidence, self.metadata_path, self.classification_path)
        second = build_catalogue(self.evidence, self.metadata_path, self.classification_path)
        self.assertEqual(first, second)
        self.assertEqual(len(first["packages"]), 1)
        self.assertEqual(first["packages"][0]["status"], "experimental")
        self.assertEqual(first["packages"][0]["archive_sha256"], self.record["sha256"])
        self.assertEqual(first["packages"][0]["source_repository"], "termux/termux-packages")
        self.assertFalse(first["packages"][0]["workstation_maintained"])

    def test_rejects_malformed_json(self):
        self.metadata_path.write_text("{not-json", encoding="utf-8")
        with self.assertRaises(CatalogueError):
            read_json(self.metadata_path)

    def test_rejects_missing_provenance(self):
        (self.evidence / "provenance/demo.json").unlink()
        with self.assertRaisesRegex(CatalogueError, "do not agree"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_duplicate_package_identity(self):
        write_json(self.evidence / "provenance/demo-copy.json", self.record)
        with self.assertRaisesRegex(CatalogueError, "duplicate provenance"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_unsupported_architecture(self):
        write_json(self.evidence / "provenance/demo.json", dict(self.record, architecture="armhf"))
        with self.assertRaisesRegex(CatalogueError, "invalid or mismatched provenance"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_provenance_audit_disagreement(self):
        write_json(self.evidence / "audits/demo.json", dict(self.audit, version="9.9"))
        with self.assertRaisesRegex(CatalogueError, "provenance/audit mismatch"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_bad_checksum_manifest(self):
        (self.evidence / "SHA256SUMS").write_text("not-a-checksum\n", encoding="utf-8")
        with self.assertRaisesRegex(CatalogueError, "malformed SHA256SUMS"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_unknown_status(self):
        self.set_classification({"schema": 1, "default_status": "verified-ish", "overrides": {}})
        with self.assertRaisesRegex(CatalogueError, "invalid classification"):
            load_classification(self.classification_path)

    def test_supported_override_requires_exact_archive_runtime_proof(self):
        self.set_classification({
            "schema": 1, "default_status": "experimental",
            "overrides": {"demo": {
                "status": "supported", "reason": "test",
                "runtime_evidence": {
                    "result": "PASS", "archive_sha256": "f" * 64,
                    "device_test_run_url": "https://github.com/example/repo/actions/runs/1",
                },
            }},
        })
        with self.assertRaisesRegex(CatalogueError, "runtime proof hash does not match"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)


if __name__ == "__main__":
    unittest.main()
