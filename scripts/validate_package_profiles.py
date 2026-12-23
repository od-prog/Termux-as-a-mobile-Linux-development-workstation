#!/usr/bin/env python3
"""Validate curated workload profiles against the generated package catalogue."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ProfileError(ValueError):
    pass


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProfileError(f"cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ProfileError(f"expected JSON object: {path}")
    return value


def build_profiles(catalogue_path: Path, profiles_path: Path) -> str:
    data = read_json(profiles_path)
    target = data.get("target")
    if (
        data.get("schema") != 1
        or not isinstance(target, dict)
        or target.get("application_id") != "com.termux.dev"
        or target.get("abi") != "arm64-v8a"
        or target.get("prefix") != "/data/data/com.termux.dev/files/usr"
        or not isinstance(data.get("profiles"), list)
        or not data["profiles"]
    ):
        raise ProfileError("invalid profile schema or target platform")
    try:
        with catalogue_path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
    except OSError as exc:
        raise ProfileError(f"cannot read catalogue {catalogue_path}: {exc}") from exc
    packages = {}
    for row in rows:
        name = row.get("package")
        if not name or name in packages:
            raise ProfileError(f"missing or duplicate package in catalogue: {name!r}")
        if row.get("status") not in {"supported", "experimental", "unavailable", "unsupported"}:
            raise ProfileError(f"invalid status for catalogue package {name}")
        packages[name] = row
    if not packages:
        raise ProfileError("catalogue is empty")

    seen_ids = set()
    rendered = [
        "# Curated package profiles", "",
        f"> Target: `{target['application_id']}`, ABI `{target['abi']}`, prefix `{target['prefix']}`.", "",
        data.get("selection_note", "Profile membership does not change package support status."), "",
    ]
    for profile in data["profiles"]:
        if not isinstance(profile, dict):
            raise ProfileError("profile entries must be objects")
        profile_id = profile.get("id")
        title = profile.get("title")
        description = profile.get("description")
        members = profile.get("packages")
        if (
            not isinstance(profile_id, str) or not SLUG.fullmatch(profile_id)
            or profile_id in seen_ids
            or not isinstance(title, str) or not title.strip()
            or not isinstance(description, str) or not description.strip()
            or not isinstance(members, list) or not members
            or not all(isinstance(name, str) and name for name in members)
            or len(members) != len(set(members))
        ):
            raise ProfileError(f"invalid profile definition: {profile_id!r}")
        seen_ids.add(profile_id)
        missing = sorted(set(members) - set(packages))
        if missing:
            raise ProfileError(f"profile {profile_id} references absent packages: {', '.join(missing)}")
        excluded = sorted(name for name in members if packages[name]["status"] in {"unavailable", "unsupported"})
        if excluded:
            raise ProfileError(f"profile {profile_id} includes unavailable/unsupported packages: {', '.join(excluded)}")
        rendered.extend([
            f"## {title}", "", description, "",
            "| Package | Version | Architecture | Catalogue status |",
            "|---|---|---|---|",
        ])
        for name in members:
            item = packages[name]
            rendered.append(
                f"| `{name}` | `{item['version']}` | `{item['architecture']}` | `{item['status']}` |"
            )
        rendered.append("")
    rendered.extend([
        "## Status semantics", "",
        "Profile membership is a curated selection, not a support promotion. Installability and support claims are governed by [the package support policy](../docs/package-support-policy.md). Consult [the full catalogue](packages.csv) for exact dependencies and archive hashes.", "",
    ])
    return "\n".join(rendered)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, default=Path("catalogue/packages.csv"))
    parser.add_argument("--profiles", type=Path, default=Path("catalogue/profiles.json"))
    parser.add_argument("--output", type=Path, default=Path("catalogue/profiles.md"))
    args = parser.parse_args()
    try:
        output = build_profiles(args.catalogue, args.profiles)
    except ProfileError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(f"Validated and rendered {len(read_json(args.profiles)['profiles'])} curated profiles.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
