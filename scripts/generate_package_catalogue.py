#!/usr/bin/env python3
"""Generate a deterministic package catalogue from custom-prefix build evidence."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

PREFIX = "/data/data/com.termux.dev/files/usr"
NAME = re.compile(r"^[a-z0-9][a-z0-9+.-]*$")
SHA = re.compile(r"^[0-9a-f]{64}$")
STATUSES = {"supported", "experimental", "unavailable", "unsupported"}


class CatalogueError(ValueError):
    pass


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogueError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise CatalogueError(f"expected JSON object: {path}")
    return value


def load_checksums(path: Path) -> dict[str, str]:
    result = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise CatalogueError(f"cannot read {path}: {exc}") from exc
    for number, line in enumerate(lines, 1):
        if not line:
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  ([^/\\][^\\]*)", line)
        if not match or ".." in Path(match.group(2)).parts:
            raise CatalogueError(f"malformed SHA256SUMS line {number}")
        digest, filename = match.groups()
        if filename in result:
            raise CatalogueError(f"duplicate checksum entry: {filename}")
        result[filename] = digest
    if not result:
        raise CatalogueError("SHA256SUMS is empty")
    return result


def load_classification(path: Path) -> tuple[str, dict]:
    data = read_json(path)
    if data.get("schema") != 1 or data.get("default_status") not in STATUSES:
        raise CatalogueError("invalid classification schema or default_status")
    overrides = data.get("overrides", {})
    if not isinstance(overrides, dict):
        raise CatalogueError("classification overrides must be an object")
    for name, item in overrides.items():
        if not isinstance(name, str) or not NAME.fullmatch(name):
            raise CatalogueError(f"invalid override package name: {name!r}")
        if not isinstance(item, dict) or item.get("status") not in STATUSES:
            raise CatalogueError(f"invalid status override for {name}")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            raise CatalogueError(f"override for {name} requires a reason")
        if item["status"] == "supported":
            proof = item.get("runtime_evidence")
            if not isinstance(proof, dict) or proof.get("result") != "PASS":
                raise CatalogueError(f"supported override for {name} requires PASS runtime evidence")
            if not isinstance(proof.get("archive_sha256"), str) or not SHA.fullmatch(proof["archive_sha256"]):
                raise CatalogueError(f"supported override for {name} requires exact archive_sha256")
            run_url = proof.get("device_test_run_url")
            if not isinstance(run_url, str) or not re.fullmatch(
                r"https://github\\.com/[^/\\s]+/[^/\\s]+/actions/runs/\\d+(?:/attempts/\\d+)?",
                run_url,
            ):
                raise CatalogueError(f"supported override for {name} requires a GitHub Actions device-test run URL")
            for stage in ("install_result", "runtime_result", "lifecycle_result"):
                if proof.get(stage) != "PASS":
                    raise CatalogueError(
                        f"supported override for {name} requires {stage}=PASS"
                    )
    return data["default_status"], overrides


def load_records(root: Path, metadata: dict) -> list[dict]:
    provenance = root / "provenance"
    audits = root / "audits"
    if not provenance.is_dir() or not audits.is_dir():
        raise CatalogueError("evidence needs provenance/ and audits/")
    package_set = read_json(root / "package-set-audit.json")
    if (
        package_set.get("schema") != 1
        or package_set.get("result") != "PASS"
        or package_set.get("prefix") != PREFIX.lstrip("/")
        or package_set.get("expected_architecture") != "aarch64"
        or package_set.get("unresolved_dependencies") != []
    ):
        raise CatalogueError("package-set audit failed or targets the wrong prefix/architecture")
    checksums = load_checksums(root / "SHA256SUMS")
    records = {}
    for path in sorted(provenance.glob("*.json")):
        item = read_json(path)
        name = item.get("package")
        if not isinstance(name, str) or not NAME.fullmatch(name):
            raise CatalogueError(f"invalid package name in {path.name}")
        if name in records:
            raise CatalogueError(f"duplicate provenance package: {name}")
        if (
            item.get("schema") != 1
            or item.get("prefix") != PREFIX
            or item.get("source_ref") != metadata["source_ref"]
            or item.get("commit") != metadata["app_commit"]
            or str(item.get("run_id")) != str(metadata["package_build_run_id"])
            or item.get("architecture") not in {"aarch64", "all"}
            or not isinstance(item.get("version"), str)
            or item.get("audit_result") != "PASS"
            or item.get("build_origin") not in {"built", "cached"}
            or not isinstance(item.get("sha256"), str)
            or not SHA.fullmatch(item["sha256"])
        ):
            raise CatalogueError(f"invalid or mismatched provenance for {name}")
        audit_name = item.get("audit_report")
        if not isinstance(audit_name, str) or Path(audit_name).name != audit_name:
            raise CatalogueError(f"unsafe audit filename for {name}")
        audit = read_json(audits / audit_name)
        for field in ("package", "version", "architecture", "deb"):
            if audit.get(field) != item.get(field):
                raise CatalogueError(f"provenance/audit mismatch for {name}: {field}")
        if (
            audit.get("result") != "PASS"
            or audit.get("official_prefix_occurrences") != 0
            or audit.get("payload_root") != PREFIX.lstrip("/")
            or checksums.get(item.get("deb")) != item["sha256"]
        ):
            raise CatalogueError(f"archive audit or checksum failed for {name}")
        records[name] = item
    expected = package_set.get("packages")
    if (
        not isinstance(expected, list)
        or not all(isinstance(n, str) and NAME.fullmatch(n) for n in expected)
        or len(expected) != len(set(expected))
        or sorted(expected) != sorted(records)
        or package_set.get("package_count") != len(records)
        or package_set.get("audited_package_count") != len(records)
        or metadata.get("package_count") != len(records)
        or set(checksums) != {item["deb"] for item in records.values()}
    ):
        raise CatalogueError("provenance, package-set audit and checksum manifest do not agree")
    return [records[name] for name in sorted(records)]



def load_publication_repairs(metadata: dict, records: list[dict]) -> dict[str, dict]:
    publication = metadata.get("publication")
    if not isinstance(publication, dict):
        raise CatalogueError("publication evidence is required")
    verification = publication.get("published_pool_verification")
    if (
        not isinstance(verification, dict)
        or verification.get("result") != "PASS"
        or verification.get("package_count") != len(records)
        or verification.get("pool_archive_count") != len(records)
        or verification.get("index_exact_match_count") != len(records)
        or verification.get("manifest_exact_match_count") != len(records)
        or verification.get("size_mismatch_count") != 0
        or verification.get("index_hash_mismatch_count") != 0
        or verification.get("reaudited_package_count") != len(records)
        or verification.get("reaudit_pass_count") != len(records)
        or verification.get("reaudit_index_identity_dependency_mismatch_count") != 0
        or verification.get("all_repaired_payload_data_archives_byte_identical") is not True
    ):
        raise CatalogueError("published pool/index/manifest reconciliation failed")
    signature = publication.get("signature_verification")
    if (
        not isinstance(signature, dict)
        or signature.get("result") != "PASS"
        or signature.get("method") != "gpgv"
        or signature.get("published_keyring_matches_source_bytes") is not True
        or signature.get("source_keyring_commit") != metadata.get("app_commit")
        or signature.get("source_keyring_sha256") != signature.get("published_keyring_sha256")
        or not isinstance(signature.get("source_keyring_sha256"), str)
        or not SHA.fullmatch(signature["source_keyring_sha256"])
        or not isinstance(signature.get("signer_fingerprint"), str)
        or not re.fullmatch(r"[0-9A-F]{40}", signature["signer_fingerprint"])
        or not isinstance(signature.get("inrelease_sha256"), str)
        or not SHA.fullmatch(signature["inrelease_sha256"])
        or not isinstance(signature.get("release_sha256"), str)
        or not SHA.fullmatch(signature["release_sha256"])
        or not isinstance(signature.get("release_gpg_sha256"), str)
        or not SHA.fullmatch(signature["release_gpg_sha256"])
        or signature.get("signed_metadata") != ["InRelease", "Release.gpg"]
        or signature.get("published_artifact_zip_sha256")
            != str(publication.get("github_pages_artifact_sha256", "")).removeprefix("sha256:")
    ):
        raise CatalogueError("APT publication signature or source trust-anchor evidence failed")
    repair_doc = publication.get("runtime_dependency_repairs")
    if (
        not isinstance(repair_doc, dict)
        or repair_doc.get("schema") != 1
        or repair_doc.get("result") != "PASS"
        or not isinstance(repair_doc.get("repaired_archives"), list)
        or repair_doc.get("repaired_package_count") != len(repair_doc["repaired_archives"])
    ):
        raise CatalogueError("runtime dependency repair evidence is missing or invalid")
    by_name = {}
    record_by_name = {item["package"]: item for item in records}
    for repair in repair_doc["repaired_archives"]:
        if not isinstance(repair, dict):
            raise CatalogueError("invalid runtime dependency repair record")
        name = repair.get("package")
        source = record_by_name.get(name)
        if (
            not isinstance(name, str)
            or source is None
            or name in by_name
            or repair.get("archive") != source.get("deb")
            or repair.get("original_sha256") != source.get("sha256")
            or not isinstance(repair.get("repaired_sha256"), str)
            or not SHA.fullmatch(repair["repaired_sha256"])
            or repair["repaired_sha256"] == source["sha256"]
            or not isinstance(repair.get("added_dependencies"), list)
            or not repair["added_dependencies"]
            or not all(isinstance(dep, str) and NAME.fullmatch(dep) for dep in repair["added_dependencies"])
        ):
            raise CatalogueError(f"runtime dependency repair does not match build provenance: {name!r}")
        by_name[name] = repair
    return by_name


def build_catalogue(evidence: Path, metadata_path: Path, classification_path: Path) -> dict:
    metadata = read_json(metadata_path)
    if (
        metadata.get("schema") != 1
        or metadata.get("prefix") != PREFIX
        or metadata.get("architecture") != "aarch64"
        or not str(metadata.get("package_build_run_id", "")).isdigit()
        or not str(metadata.get("device_test_run_id", "")).isdigit()
    ):
        raise CatalogueError("invalid evidence metadata or target profile")
    for key in ("package_archive_artifact_sha256", "package_evidence_artifact_sha256"):
        digest = str(metadata.get(key, "")).removeprefix("sha256:")
        if not SHA.fullmatch(digest):
            raise CatalogueError(f"invalid artifact ZIP digest: {key}")
    default, overrides = load_classification(classification_path)
    records = load_records(evidence, metadata)
    repairs = load_publication_repairs(metadata, records)
    names = {item["package"] for item in records}
    unknown = sorted(set(overrides) - names)
    if unknown:
        raise CatalogueError(f"classification refers to absent packages: {', '.join(unknown)}")
    packages = []
    for item in records:
        override = overrides.get(item["package"], {})
        status = override.get("status", default)
        proof = override.get("runtime_evidence")
        repair = repairs.get(item["package"])
        published_sha256 = repair["repaired_sha256"] if repair else item["sha256"]
        added_dependencies = repair["added_dependencies"] if repair else []
        depends = item.get("depends", "")
        for dependency in added_dependencies:
            if dependency not in [part.strip().split(" ", 1)[0] for part in depends.split(",") if part.strip()]:
                depends = f"{depends}, {dependency}" if depends else dependency
        if status == "supported" and proof.get("archive_sha256") != published_sha256:
            raise CatalogueError(f"runtime proof hash does not match published {item['package']} archive")
        packages.append({
            "package": item["package"],
            "version": item["version"],
            "architecture": item["architecture"],
            "status": status,
            "depends": depends,
            "pre_depends": item.get("pre_depends", ""),
            "source_repository": metadata["source_repository"],
            "source_ref": metadata["source_ref"],
            "workstation_maintained": False,
            "distribution_integration": "od-prog/termux-app",
            "build_candidate_sha256": item["sha256"],
            "archive_sha256": published_sha256,
            "publication_repaired": bool(repair),
            "publication_added_dependencies": ", ".join(added_dependencies),
        })
    counts = {status: sum(p["status"] == status for p in packages) for status in sorted(STATUSES)}
    return {"metadata": metadata, "packages": packages, "counts": counts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--metadata", type=Path, default=Path("catalogue/source-evidence.json"))
    parser.add_argument("--classification", type=Path, default=Path("catalogue/classification.json"))
    parser.add_argument("--csv-out", type=Path, default=Path("catalogue/packages.csv"))
    parser.add_argument("--markdown-out", type=Path, default=Path("catalogue/README.md"))
    args = parser.parse_args()
    try:
        result = build_catalogue(args.evidence_dir, args.metadata, args.classification)
    except CatalogueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    with args.csv_out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["package", "version", "architecture", "status", "depends", "pre_depends", "source_repository", "source_ref", "workstation_maintained", "distribution_integration", "build_candidate_sha256", "archive_sha256", "publication_repaired", "publication_added_dependencies"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(result["packages"])
    meta = result["metadata"]
    counts = result["counts"]
    summary = [
        "# Generated custom-prefix package catalogue", "",
        "> Generated from termux-app build evidence; do not edit packages.csv by hand.", "",
        f"- Build run: [{meta['package_build_run_id']}]({meta['package_build_run_url']})",
        f"- App commit: [{meta['app_commit']}]({meta['app_commit_url']})",
        f"- Upstream source: [{meta['source_ref']}]({meta['source_ref_url']})",
        f"- Prefix: {meta['prefix']}",
        f"- Package records: {len(result['packages'])}",
        f"- Published index reconciliation: {meta.get('published_index_snapshot', {}).get('reconciliation_status', 'not recorded')}",
        "", "| Status | Count |", "|---|---:|",
    ]
    summary.extend(f"| {status} | {count} |" for status, count in counts.items())
    summary.extend([
        "", "Full package/version/architecture/dependency/archive-checksum data: [packages.csv](packages.csv).",
        "", "Build and archive audit evidence is not device runtime proof. See [package support policy](../docs/package-support-policy.md).", "",
    ])
    args.markdown_out.write_text("\n".join(summary), encoding="utf-8")
    print(f"Generated {len(result['packages'])} package records: {json.dumps(counts, sort_keys=True)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
