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
            "publication": {
                "github_pages_artifact_sha256": "sha256:" + "c" * 64,
                "signature_verification": {
                    "result": "PASS", "method": "gpgv",
                    "published_keyring_matches_source_bytes": True,
                    "source_keyring_commit": "c" * 40,
                    "source_keyring_sha256": "d" * 64,
                    "published_keyring_sha256": "d" * 64,
                    "signer_fingerprint": "A" * 40,
                    "inrelease_sha256": "e" * 64,
                    "release_sha256": "f" * 64,
                    "release_gpg_sha256": "1" * 64,
                    "signed_metadata": ["InRelease", "Release.gpg"],
                    "published_artifact_zip_sha256": "c" * 64,
                },
                "published_pool_verification": {
                    "result": "PASS", "package_count": 1, "pool_archive_count": 1,
                    "index_exact_match_count": 1, "manifest_exact_match_count": 1,
                    "size_mismatch_count": 0, "index_hash_mismatch_count": 0,
                    "reaudited_package_count": 1, "reaudit_pass_count": 1,
                    "reaudit_index_identity_dependency_mismatch_count": 0,
                    "all_repaired_payload_data_archives_byte_identical": True,
                },
                "runtime_dependency_repairs": {
                    "schema": 1, "result": "PASS", "repaired_package_count": 0,
                    "repaired_archives": [],
                },
            },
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

    def test_rejects_incomplete_published_archive_reaudit(self):
        self.metadata["publication"]["published_pool_verification"]["reaudit_pass_count"] = 0
        write_json(self.metadata_path, self.metadata)
        with self.assertRaisesRegex(CatalogueError, "published pool/index/manifest"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_rejects_unverified_apt_publication_signature(self):
        self.metadata["publication"]["signature_verification"]["result"] = "FAIL"
        write_json(self.metadata_path, self.metadata)
        with self.assertRaisesRegex(CatalogueError, "signature or source trust-anchor"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_publication_repair_changes_published_hash_and_dependencies(self):
        self.metadata["publication"]["runtime_dependency_repairs"] = {
            "schema": 1, "result": "PASS", "repaired_package_count": 1,
            "repaired_archives": [{
                "package": "demo", "archive": self.record["deb"],
                "original_sha256": self.record["sha256"], "repaired_sha256": "f" * 64,
                "added_dependencies": ["zlib"],
            }],
        }
        write_json(self.metadata_path, self.metadata)
        package = build_catalogue(self.evidence, self.metadata_path, self.classification_path)["packages"][0]
        self.assertEqual(package["build_candidate_sha256"], self.record["sha256"])
        self.assertEqual(package["archive_sha256"], "f" * 64)
        self.assertEqual(package["depends"], "libc, zlib")
        self.assertTrue(package["publication_repaired"])

    def test_rejects_repair_not_linked_to_build_candidate(self):
        self.metadata["publication"]["runtime_dependency_repairs"] = {
            "schema": 1, "result": "PASS", "repaired_package_count": 1,
            "repaired_archives": [{
                "package": "demo", "archive": self.record["deb"],
                "original_sha256": "a" * 64, "repaired_sha256": "f" * 64,
                "added_dependencies": ["zlib"],
            }],
        }
        write_json(self.metadata_path, self.metadata)
        with self.assertRaisesRegex(CatalogueError, "does not match build provenance"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)

    def test_supported_override_matches_published_repaired_archive(self):
        self.metadata["publication"]["runtime_dependency_repairs"] = {
            "schema": 1, "result": "PASS", "repaired_package_count": 1,
            "repaired_archives": [{
                "package": "demo", "archive": self.record["deb"],
                "original_sha256": self.record["sha256"], "repaired_sha256": "f" * 64,
                "added_dependencies": ["zlib"],
            }],
        }
        self.set_classification({
            "schema": 1, "default_status": "experimental",
            "overrides": {"demo": {
                "status": "supported", "reason": "exact published archive smoke test",
                "runtime_evidence": {
                    "result": "PASS", "archive_sha256": "f" * 64,
                    "device_test_run_url": "https://github.com/example/repo/actions/runs/1",
                    "install_result": "PASS",
                    "runtime_result": "PASS",
                    "lifecycle_result": "PASS",
                },
            }},
        })
        write_json(self.metadata_path, self.metadata)
        package = build_catalogue(self.evidence, self.metadata_path, self.classification_path)["packages"][0]
        self.assertEqual(package["status"], "supported")
        self.assertEqual(package["archive_sha256"], "f" * 64)

    def test_supported_override_requires_install_runtime_and_lifecycle_passes(self):
        self.set_classification({
            "schema": 1, "default_status": "experimental",
            "overrides": {"demo": {
                "status": "supported", "reason": "test",
                "runtime_evidence": {
                    "result": "PASS", "archive_sha256": self.record["sha256"],
                    "device_test_run_url": "https://github.com/example/repo/actions/runs/123",
                    "install_result": "PASS", "runtime_result": "PASS",
                    "lifecycle_result": "FAIL",
                },
            }},
        })
        with self.assertRaisesRegex(CatalogueError, "lifecycle_result=PASS"):
            load_classification(self.classification_path)

    def test_supported_override_requires_exact_archive_runtime_proof(self):
        self.set_classification({
            "schema": 1, "default_status": "experimental",
            "overrides": {"demo": {
                "status": "supported", "reason": "test",
                "runtime_evidence": {
                    "result": "PASS", "archive_sha256": "f" * 64,
                    "device_test_run_url": "https://github.com/example/repo/actions/runs/1",
                    "install_result": "PASS",
                    "runtime_result": "PASS",
                    "lifecycle_result": "PASS",
                },
            }},
        })
        with self.assertRaisesRegex(CatalogueError, "runtime proof hash does not match"):
            build_catalogue(self.evidence, self.metadata_path, self.classification_path)


if __name__ == "__main__":
    unittest.main()
