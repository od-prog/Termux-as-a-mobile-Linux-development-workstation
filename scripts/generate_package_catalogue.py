#!/usr/bin/env python3
"""Generate a deterministic workstation package catalogue from app build evidence."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

STATUSES = {"supported", "experimental", "unavailable", "unsupported"}
EXPECTED_PREFIX = "/data/data/com.termux.dev/files/usr"
PACKAGE_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]*$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class CatalogueError(ValueError):
    """Raised when source evidence is incomplete or inconsistent."""


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise CatalogueError(f"cannot read {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise CatalogueError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise CatalogueError(f"expected a JSON object in {path}")
    return value


def validate_metadata(metadata: dict) -> None:
    required = {
        "schema", "app_repository", "app_commit", "package_build_run_id",
        "package_archive_artifact", "package_archive_artifact_sha256",
        "package_evidence_artifact", "package_evidence_artifact_sha256",
        "source_repository", "source_ref", "prefix", "architecture",
        "package_count", "device_test_run_id", "device_test_result",
    }
    missing = sorted(required - metadata.keys())
    if missing:
        raise CatalogueError(f"evidence metadata missing fields: {', '.join(missing)}")
    if metadata["schema"] != 1:
        raise CatalogueError("unsupported evidence metadata schema")
    if metadata["prefix"] != EXPECTED_PREFIX:
        raise CatalogueError(f"unexpected custom prefix: {metadata['prefix']!r}")
    for key in ("package_archive_artifact_sha256", "package_evidence_artifact_sha256"):
        digest = metadata[key].removeprefix("sha256:")
        if not SHA256_RE.fullmatch(digest):
            raise CatalogueError(f"invalid SHA-256 in {key}")
    if not str(metadata["package_build_run_id"]).isdigit():
        raise CatalogueError("package_build_run_id must be numeric")
    if not str(metadata["device_test_run_id"]).isdigit():
        raise CatalogueError("device_test_run_id must be numeric")
    if metadata["architecture"] != "aarch64":
        raise CatalogueError("this catalogue generator currently requires aarch64 build evidence")


def read_checksum_manifest(path: Path) -> dict[str, str]:
    checksums: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise CatalogueError(f"cannot read checksum manifest {path}: {exc}") from exc
    for number, line in enumerate(lines, 1):
        if not line:
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  ([^/\\][^\\]*)", line)
        if not match or ".." in Path(match.group(2)).parts:
            raise CatalogueError(f"malformed SHA256SUMS line {number}")
        digest, filename = match.groups()
        if filename in checksums:
            raise CatalogueError(f"duplicate checksum entry: {filename}")
        checksums[filename] = digest
    if not checksums:
        raise CatalogueError("SHA256SUMS is empty")
    return checksums


def load_classification(path: Path) -> tuple[str, dict[str, dict]]:
    data = read_json(path)
    if data.get("schema") != 1:
        raise CatalogueError("unsupported classification schema")
    default_status = data.get("default_status")
    if default_status not in STATUSES:
        raise CatalogueError(f"invalid default_status: {default_status!r}")
    overrides = data.get("overrides", {})
    if not isinstance(overrides, dict):
        raise CatalogueError("classification overrides must be an object")
    for name, override in overrides.items():
        if not isinstance(name, str) or not PACKAGE_RE.fullmatch(name):
            raise CatalogueError(f"invalid package name in classification: {name!r}")
        if not isinstance(override, dict) or override.get("status") not in STATUSES:
            raise CatalogueError(f"invalid classification override for {name!r}")
        if not isinstance(override.get("reason"), str) or not override["reason"].strip():
            raise CatalogueError(f"classification override for {name!r} needs a reason")
        if override["status"] == "supported":
            runtime = override.get("runtime_evidence")
            if not isinstance(runtime, dict):
                raise CatalogueError(f"supported override for {name!r} requires runtime_evidence")
            if runtime.get("result") != "PASS":
                raise CatalogueError(f"supported override for {name!r} requires PASS runtime evidence")
            if not isinstance(runtime.get("archive_sha256"), str) or not SHA256_RE.fullmatch(runtime["archive_sha256"]):
                raise CatalogueError(f"supported override for {name!r} requires an exact archive_sha256")
            if not isinstance(runtime.get("device_test_run_url"), str) or not runtime["device_test_run_url"].startswith("https://github.com/"):
                raise CatalogueError(f"supported override for {name!r} requires device_test_run_url")
    return default_status, overrides


def load_evidence(evidence_dir: Path, metadata: dict) -> list[dict]:
    provenance_dir = evidence_dir / "provenance"
    audits_dir = evidence_dir / "audits"
    if not provenance_dir.is_dir() or not audits_dir.is_dir():
        raise CatalogueError("evidence directory must contain provenance/ and audits/")
    package_set = read_json(evidence_dir / "package-set-audit.json")
    if package_set.get("schema") != 1:
        raise CatalogueError("unsupported package-set audit schema")
    if package_set.get("prefix") != EXPECTED_PREFIX.lstrip("/"):
        raise CatalogueError("package-set audit prefix does not match custom prefix")
    if package_set.get("expected_architecture") != metadata["architecture"]:
        raise CatalogueError("package-set audit architecture mismatch")
    if package_set.get("result") != "PASS":
        raise CatalogueError("package-set audit did not pass")
    if package_set.get("unresolved_dependencies") != []:
        raise CatalogueError("package-set audit contains unresolved dependencies")

    checksums = read_checksum_manifest(evidence_dir / "SHA256SUMS")
    records: dict[str, dict] = {}
    for path in sorted(provenance_dir.glob("*.json")):
        record = read_json(path)
        name = record.get("package")
        if not isinstance(name, str) or not PACKAGE_RE.fullmatch(name):
            raise CatalogueError(f"invalid package identity in {path.name}")
        if name in records:
            raise CatalogueError(f"duplicate provenance record for {name}")
        if record.get("schema") != 1:
            raise CatalogueError(f"unsupported provenance schema for {name}")
        if record.get("prefix") != EXPECTED_PREFIX:
            raise CatalogueError(f"wrong prefix for {name}")
        if record.get("source_ref") != metadata["source_ref"]:
            raise CatalogueError(f"source revision mismatch for {name}")
        if record.get("commit") != metadata["app_commit"]:
            raise CatalogueError(f"app commit mismatch for {name}")
        if str(record.get("run_id")) != str(metadata["package_build_run_id"]):
            raise CatalogueError(f"build run mismatch for {name}")
        if record.get("architecture") not in {metadata["architecture"], "all"}:
            raise CatalogueError(f"unsupported architecture for {name}")
        if not isinstance(record.get("version"), str) or not record["version"]:
            raise CatalogueError(f"missing version for {name}")
        if not isinstance(record.get("sha256"), str) or not SHA256_RE.fullmatch(record["sha256"]):
            raise CatalogueError(f"invalid archive SHA-256 for {name}")
        if record.get("build_origin") not in {"built", "cached"}:
            raise CatalogueError(f"invalid build_origin for {name}")
        if record.get("audit_result") != "PASS":
            raise CatalogueError(f"archive audit did not pass for {name}")
        audit_name = record.get("audit_report")
        if not isinstance(audit_name, str) or Path(audit_name).name != audit_name:
            raise CatalogueError(f"unsafe audit report name for {name}")
        audit = read_json(audits_dir / audit_name)
        for field in ("package", "version", "architecture", "deb"):
            if audit.get(field) != record.get(field):
                raise CatalogueError(f"provenance/audit mismatch for {name}: {field}")
        if audit.get("result") != "PASS" or audit.get("official_prefix_occurrences") != 0:
            raise CatalogueError(f"custom-prefix audit failed for {name}")
        if audit.get("payload_root") != EXPECTED_PREFIX.lstrip("/"):
            raise CatalogueError(f"payload root mismatch for {name}")
        if record.get("sha256") != checksums.get(record.get("deb")):
            raise CatalogueError(f"archive checksum manifest mismatch for {name}")
        records[name] = record

    expected_names = package_set.get("packages")
    if (
        not isinstance(expected_names, list)
        or not all(isinstance(name, str) and PACKAGE_RE.fullmatch(name) for name in expected_names)
        or len(expected_names) != len(set(expected_names))
    ):
        raise CatalogueError("package-set audit package list is malformed or duplicated")
    if sorted(records) != sorted(expected_names):
        raise CatalogueError("provenance package set does not match package-set audit")
    if package_set.get("package_count") != len(records):
        raise CatalogueError("package-set audit package_count mismatch")
    if package_set.get("audited_package_count") != len(records):
        raise CatalogueError("package-set audit audited_package_count mismatch")
    if metadata.get("package_count") != len(records):
        raise CatalogueError("evidence metadata package_count mismatch")
    if set(checksums) != {r["deb"] for r in records.values()}:
        raise CatalogueError("SHA256SUMS does not exactly cover provenance archives")
    return [records[name] for name in sorted(records)]


def generate(evidence_dir: Path, metadata_path: Path, classification_path: Path) -> dict:
    metadata = read_json(metadata_path)
    validate_metadata(metadata)
    default_status, overrides = load_classification(classification_path)
    records = load_evidence(evidence_dir, metadata)
    record_names = {record["package"] for record in records}
    unknown_overrides = sorted(set(overrides) - record_names)
    if unknown_overrides:
        raise CatalogueError(f"classification overrides reference absent packages: {', '.join(unknown_overrides)}")
    packages = []
    for record in records:
        override = overrides.get(record["package"], {})
        status = override.get("status", default_status)
        runtime_evidence = override.get("runtime_evidence")
        if status == "supported" and runtime_evidence.get("archive_sha256") != record["sha256"]:
            raise CatalogueError(
                f"supported runtime evidence for {record['package']!r} does not match this archive SHA-256"
            )
        reason = override.get("reason") or (
            "Build and archive audit evidence exists; exact archive-hash-linked device runtime evidence is not established."
        )
        packages.append({
            "name": record["package"],
            "version": record["version"],
            "architecture": record["architecture"],
            "depends": record.get("depends", ""),
            "pre_depends": record.get("pre_depends", ""),
            "provides": record.get("provides", ""),
            "source_package": record.get("source_package", record["package"]),
            "status": status,
            "status_reason": reason,
            "ownership": {
                "source": "termux/termux-packages",
                "source_ref": record["source_ref"],
                "workstation_maintained": False,
                "distribution_integration": "od-prog/termux-app",
            },
            "archive": {
                "filename": record["deb"],
                "sha256": record["sha256"],
                "size_bytes": record["size_bytes"],
                "build_origin": record["build_origin"],
                "audit_result": record["audit_result"],
            },
            "provenance": {
                "app_repository": metadata["app_repository"],
                "app_commit": record["commit"],
                "package_build_run_id": record["run_id"],
                "run_attempt": record["run_attempt"],
                "builder_digest": record["builder_digest"],
                "package_set_hash": record["package_set_hash"],
                "workflow_hash": record["workflow_hash"],
                "package_log_sha256": record["package_log_sha256"],
            },
            "custom_prefix": record["prefix"],
            "runtime_validation": ({
                "status": "proven_for_exact_archive",
                **runtime_evidence,
            } if status == "supported" else {
                "status": "not_proven_for_this_archive",
                "evidence_note": "See docs/package-support-policy.md; build and payload audit are not installation/runtime proof.",
            }),
        })
    return {
        "schema": 1,
        "catalogue_kind": "evidence_snapshot",
        "generated_by": "scripts/generate_package_catalogue.py",
        "source_evidence": metadata,
        "package_count": len(packages),
        "status_counts": {status: sum(p["status"] == status for p in packages) for status in sorted(STATUSES)},
        "packages": packages,
    }


def render_markdown(catalogue: dict) -> str:
    meta = catalogue["source_evidence"]
    counts = catalogue["status_counts"]
    publication = meta.get("published_index_snapshot", {})
    lines = [
        "# Generated custom-prefix package catalogue", "",
        "> Generated from the termux-app package evidence artifact. Do not edit the CSV by hand; regenerate it with scripts/generate_package_catalogue.py.", "",
        f"- Build run: [{meta['package_build_run_id']}]({meta['package_build_run_url']})",
        f"- App commit: [{meta['app_commit']}]({meta['app_commit_url']})",
        f"- Upstream package source: [{meta['source_ref']}]({meta['source_ref_url']})",
        f"- Custom prefix: {meta['prefix']}",
        f"- Package records: **{catalogue['package_count']}**",
        f"- Published APT index reconciliation: **{publication.get('reconciliation_status', 'not recorded')}**",
        "", "| Status | Count |", "|---|---:|",
    ]
    for status in sorted(counts):
        lines.append(f"| {status} | {counts[status]} |")
    lines += [
        "", "The complete package/version/architecture/dependency/archive-checksum list is [packages.csv](packages.csv).",
        "", "All current entries are experimental: the source artifact has successful build and archive-audit evidence, but exact archive-hash-linked device runtime evidence has not been established for this build snapshot.",
        "", "See [package support policy](../docs/package-support-policy.md) for status definitions, evidence thresholds, ownership, lifecycle and limitations.", "",
    ]
    return "\n".join(lines)


def render_csv(catalogue: dict) -> str:
    from io import StringIO
    output = StringIO(newline="")
    fields = [
        "package", "version", "architecture", "status", "depends", "pre_depends",
        "provides", "source_package", "archive_filename", "archive_sha256",
        "size_bytes", "build_origin", "audit_result",
    ]
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for package in catalogue["packages"]:
        writer.writerow({
            "package": package["name"],
            "version": package["version"],
            "architecture": package["architecture"],
            "status": package["status"],
            "depends": package["depends"],
            "pre_depends": package["pre_depends"],
            "provides": package["provides"],
            "source_package": package["source_package"],
            "archive_filename": package["archive"]["filename"],
            "archive_sha256": package["archive"]["sha256"],
            "size_bytes": package["archive"]["size_bytes"],
            "build_origin": package["archive"]["build_origin"],
            "audit_result": package["archive"]["audit_result"],
        })
    return output.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, default=Path("catalogue/source-evidence.json"))
    parser.add_argument("--classification", type=Path, default=Path("catalogue/classification.json"))
    parser.add_argument("--csv-out", type=Path, default=Path("catalogue/packages.csv"))
    parser.add_argument("--markdown-out", type=Path, default=Path("catalogue/README.md"))
    args = parser.parse_args()
    try:
        catalogue = generate(args.evidence_dir, args.metadata, args.classification)
    except CatalogueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
    args.csv_out.write_text(render_csv(catalogue), encoding="utf-8", newline="")
    args.markdown_out.write_text(render_markdown(catalogue), encoding="utf-8")
    print(f"Generated {catalogue['package_count']} package records")
    print(json.dumps(catalogue["status_counts"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
