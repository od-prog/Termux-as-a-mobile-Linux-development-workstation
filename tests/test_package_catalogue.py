import json
import tempfile
import unittest
from pathlib import Path

from scripts.generate_package_catalogue import (
    CatalogueError,
    generate,
    load_classification,
    load_evidence,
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
            "schema": 1,
            "app_repository": "od-prog/termux-app",
            "app_commit": "c" * 40,
            "package_build_run_id": "12345",
            "package_archive_artifact": "debs.zip",
            "package_archive_artifact_sha256": "sha256:" + "a" * 64,
            "package_evidence_artifact": "evidence.zip",
            "package_evidence_artifact_sha256": "sha256:" + "b" * 64,
            "source_repository": "termux/termux-packages",
            "source_ref": "d" * 40,
            "prefix": PREFIX,
            "architecture": "aarch64",
            "package_count": 1,
            "device_test_run_id": "67890",
            "device_test_result": "cancelled",
        }
        self.record = {
            "schema": 1,
            "deb": "demo_1.0_aarch64.deb",
            "sha256": "e" * 64,
            "size_bytes": 123,
            "package": "demo",
            "version": "1.0",
            "architecture": "aarch64",
            "source_package": "demo",
            "depends": "libc",
            "pre_depends": "",
            "provides": "demo-virtual",
            "prefix": PREFIX,
            "source_ref": self.metadata["source_ref"],
            "builder_digest": "sha256:" + "f" * 64,
            "package_set_hash": "1" * 64,
            "workflow_hash": "2" * 64,
            "commit": self.metadata["app_commit"],
            "run_id": "12345",
            "run_attempt": "1",
            "created_at": "2026-12-22T00:00:00+00:00",
            "audit_report": "demo_1.0_aarch64.deb.json",
            "audit_result": "PASS",
            "build_origin": "built",
            "package_log_package": "demo",
            "package_log": "logs/demo.log",
            "package_log_sha256": "3" * 64,
        }
        self.audit = {
            "package": "demo",
            "version": "1.0",
            "architecture": "aarch64",
            "deb": self.record["deb"],
            "result": "PASS",
            "official_prefix_occurrences": 0,
            "payload_root": PREFIX.lstrip("/"),
        }
        write_json(self.evidence / "provenance/demo.json", self.record)
        write_json(self.evidence / "audits" / self.record["audit_report"], self.audit)
        write_json(self.evidence / "package-set-audit.json", {
            "schema": 1,
            "prefix": PREFIX.lstrip("/"),
            "expected_architecture": "aarch64",
            "result": "PASS",
            "package_count": 1,
            "audited_package_count": 1,
            "unresolved_dependencies": [],
            "packages": ["demo"],
        })
        (self.evidence / "SHA256SUMS").write_text(
            f"{self.record['sha256']}  {self.record['deb']}\n", encoding="utf-8"
        )
        write_json(self.metadata_path, self.metadata)
        write_json(self.classification_path, {"schema": 1, "default_status": "experimental", "overrides": {}})

    def tearDown(self):
        self.temp.cleanup()

    def test_generates_deterministic_experimental_catalogue(self):
        first = generate(self.evidence, self.metadata_path, self.classification_path)
        second = generate(self.evidence, self.metadata_path, self.classification_path)
        self.assertEqual(first, second)
        self.assertEqual(first["package_count"], 1)
        package = first["packages"][0]
        self.assertEqual(package["status"], "experimental")
        self.assertEqual(package["version"], "1.0")
        self.assertEqual(package["archive"]["sha256"], self.record["sha256"])
        self.assertFalse(package["ownership"]["workstation_maintained"])

    def test_rejects_malformed_source_metadata(self):
        self.metadata_path.write_text("{not-json", encoding="utf-8")
        with self.assertRaises(CatalogueError):
            read_json(self.metadata_path)

    def test_rejects_missing_provenance(self):
        (self.evidence / "provenance/demo.json").unlink()
        with self.assertRaisesRegex(CatalogueError, "does not match package-set audit"):
            load_evidence(self.evidence, self.metadata)

    def test_rejects_duplicate_package_identity(self):
        write_json(self.evidence / "provenance/demo-copy.json", self.record)
        with self.assertRaisesRegex(CatalogueError, "duplicate provenance"):
            load_evidence(self.evidence, self.metadata)

    def test_rejects_unsupported_architecture(self):
        bad = dict(self.record, architecture="armhf")
        write_json(self.evidence / "provenance/demo.json", bad)
        with self.assertRaisesRegex(CatalogueError, "unsupported architecture"):
            load_evidence(self.evidence, self.metadata)

    def test_rejects_provenance_audit_disagreement(self):
        bad_audit = dict(self.audit, version="9.9")
        write_json(self.evidence / "audits" / self.record["audit_report"], bad_audit)
        with self.assertRaisesRegex(CatalogueError, "provenance/audit mismatch"):
            load_evidence(self.evidence, self.metadata)

    def test_rejects_bad_checksum_manifest(self):
        (self.evidence / "SHA256SUMS").write_text("not-a-checksum\n", encoding="utf-8")
        with self.assertRaisesRegex(CatalogueError, "malformed SHA256SUMS"):
            load_evidence(self.evidence, self.metadata)

    def test_rejects_unknown_status(self):
        write_json(self.classification_path, {"schema": 1, "default_status": "verified-ish", "overrides": {}})
        with self.assertRaisesRegex(CatalogueError, "invalid default_status"):
            load_classification(self.classification_path)

    def test_supported_override_requires_exact_runtime_evidence(self):
        write_json(self.classification_path, {
            "schema": 1,
            "default_status": "experimental",
            "overrides": {"demo": {
                "status": "supported", "reason": "test",
                "runtime_evidence": {
                    "result": "PASS", "archive_sha256": "f" * 64,
                    "device_test_run_url": "https://github.com/example/repo/actions/runs/1"
                }
            }},
        })
        with self.assertRaisesRegex(CatalogueError, "does not match this archive SHA-256"):
            generate(self.evidence, self.metadata_path, self.classification_path)


if __name__ == "__main__":
    unittest.main()
