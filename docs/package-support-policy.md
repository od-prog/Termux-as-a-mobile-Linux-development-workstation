# Custom-prefix package support policy

**Status:** initial policy proposal for workstation issue [#34](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/34). This policy governs workstation curation and support claims; it does not change the app, APT repository, signing keys or upstream Termux policy.

## 1. Supported platform boundary

The initial catalogue target is ARM64 Android:

- Android ABI: `arm64-v8a`; Termux package architecture: `aarch64`; architecture-independent packages may declare `all`.
- Application identity: `com.termux.dev`.
- Prefix: `/data/data/com.termux.dev/files/usr`.
- APT suite/component: `stable main`.
- Repository: `https://od-prog.github.io/termux-app/apt`.

A package built for this prefix is not thereby compatible with the official `com.termux` prefix. Do not copy packages between prefixes or infer support for other ABIs, Android releases, app identities or PRoot environments from an ARM64 archive audit.

## 2. Package status definitions

Every package record has exactly one status:

| Status | Meaning | Minimum evidence |
|---|---|---|
| `supported` | Recommended for the explicitly named device/ABI/app profile. | Present in the intended signed APT index; exact version, architecture and archive SHA-256 match provenance; custom-prefix payload audit passes; dependencies resolve; clean install and package-specific runtime smoke test pass on the target profile; relevant upgrade/removal or rollback behavior is tested; no unresolved transaction anomaly affects the claim. |
| `experimental` | Build evidence exists, but runtime, lifecycle, freshness or exact-artifact evidence is incomplete. | Conservative default. A successful build/audit alone belongs here. |
| `unavailable` | Requested or planned for a profile, but absent from the selected signed repository snapshot. | Record package request, ABI/prefix, repository snapshot and reason. Absence from one build set is not proof of global unavailability. |
| `unsupported` | Explicitly excluded for a documented target or use case. | Reviewed reason, affected profile, evidence/known incompatibility and reconsideration condition. Never use as a synonym for “not yet tested.” |

A classification override must include a non-empty reason. A `supported` override must include the exact published archive SHA-256, a GitHub Actions device-test run URL, and explicit `PASS` results for installation, package-specific runtime, and lifecycle testing. The generator rejects a hash that differs from the current published archive and rejects any missing or non-PASS stage. Reviewers must inspect the linked run and its device/artifact evidence; the URL shape alone is not proof. Unknown statuses and overrides for packages absent from the evidence set are rejected.

## 3. Evidence ladder

Evidence is cumulative; a later stage does not erase earlier failures.

1. **Source/build provenance:** pinned `termux/termux-packages` source revision, app integration commit, builder image digest, package-set/workflow hashes, run ID/attempt, package log digest, package version, architecture and individual archive SHA-256.
2. **Archive audit:** inspect .deb control metadata and payload; verify expected custom-prefix root, no official-prefix payload occurrences, and resolved package-set dependency closure. This is not installation proof.
3. **Publication:** exact archive appears in the intended signed APT snapshot. Compare `Package`, `Version`, `Architecture`, `Depends`, `Pre-Depends`, `Provides`, `Filename`, `Size` and `SHA256` against provenance. A GitHub artifact ZIP digest is not an individual .deb digest.
4. **Installation:** install the exact archive hash into the custom prefix using the intended app/bootstrap and dependency resolver; capture dpkg state and transaction logs.
5. **Runtime:** execute package-specific smoke tests with the official Termux package tree unavailable or otherwise proven not to satisfy runtime lookups. Record device, Android, ABI, app commit, prefix, versions and outputs.
6. **Lifecycle:** test upgrade and removal/rollback where applicable. Test interrupted-transaction recovery separately; a successful fresh install does not prove recovery.

For `supported`, runtime evidence must identify the exact package archive SHA-256 and repository snapshot. A version-only match is insufficient. If a package is rebuilt with the same version but a different hash, prior runtime evidence does not automatically transfer.

Re-evaluate when archive hash, version, upstream source, app/bootstrap compatibility, dependency closure or target platform changes. Failed, cancelled, truncated or incomplete device runs cannot count as passes. Stale tests remain historical evidence only.

## 4. Current evidence snapshot

The generated catalogue in [../catalogue/README.md](../catalogue/README.md) derives from the package evidence artifact for [app run 51059921234](https://github.com/od-prog/termux-app/actions/runs/51059921234):

- App commit: `c9c2034600bd0a854c21cc9080883d2790c64d2c`.
- Upstream source: `termux/termux-packages` commit `4ab6d15787bd8e7bf697f78e73c008bad0037c55`.
- Evidence artifact ZIP SHA-256: `f13867fd72b02feaf115ad9fc3667f511b3928971df7754857936752f307f064`.
- Package archive artifact ZIP SHA-256: `cde2a4313c26dcd9618c0d3f36720f693419e03956986b6cc63d889892a626fb`.
- 214 provenance records and 214 matching archive audits; package-set audit PASS with no unresolved dependencies. The set contains 199 `aarch64` and 15 `all` packages. Each audit reports PASS and zero official-prefix occurrences; provenance SHA-256 values match the artifact's `SHA256SUMS`.

The two ZIP digests identify GitHub artifact archives. Each CSV row separately records its individual .deb SHA-256.

**These are build/archive results, not proof that all 214 packages have been installed or run.** All 214 catalogue entries are therefore `experimental`.

Historical device run [50687602634](https://github.com/od-prog/termux-app/actions/runs/50687602634) passed its own checks for clang, git, python, make and cmake and exercised a Git downgrade/upgrade. It used an earlier app/package artifact at commit `1a6c1efd25969c9397ee96253ed793f5b6ff98dd`, not the exact archive hashes in this catalogue. Its log also records disappearance of `pyunbound` during dpkg unpack; the cause was not established. It is not exact-hash runtime proof for this catalogue snapshot.

The later device run [51279359037](https://github.com/od-prog/termux-app/actions/runs/51279359037) installed the custom app and completed bootstrap, APT index retrieval and `apt-get check`, but package installation did not complete. The runner reported ADB shell status 255 and the workflow was cancelled. The cause is unknown. This is not a device-installation pass and does not promote packages to `supported`.

The `gh-pages` snapshot's InRelease date is 22 Dec 2026 12:40:43 GMT and it declares an 87,049-byte Packages index with SHA-256 `ae11c18c5650631e46d601f0aaaa253f46fa60b22e232b9022cde717302a8e05`; it lists 214 packages (199 `aarch64`, 15 `all`). An initial comparison of build-candidate hashes against the published index found 203 exact matches and 11 differences. Those 11 are now explained by the APT staging pipeline's `runtime_dependency_repairs` report (PASS): it adds missing runtime dependencies to package control metadata for binutils-cross, blk-utils, cmake, cmake-curses-gui, findutils, libcurl, libmagic, sed, subversion, subversion-perl and util-linux. For every affected package, the build-candidate .deb matches the recorded `original_sha256`, the published pool .deb matches `repaired_sha256`, and the `data.tar.xz` payload is byte-identical; only control metadata changes. The added dependencies match the repaired control files and published Packages stanzas. All 214 post-repair audits pass. A byte-level check of the published `gh-pages` artifact found 214/214 pool archives matching both the Packages index and publication manifest, with zero size or hash mismatches. The catalogue therefore records `build_candidate_sha256` separately from the exact published `archive_sha256`, and reports the repaired dependency metadata. Full artifact identities and all 11 original/repaired hashes are recorded in [source-evidence.json](../catalogue/source-evidence.json). The published `InRelease` and detached `Release.gpg` signatures were independently verified with `gpgv 2.4.7`. The published keyring bytes match `scripts/ci/apt/custom-prefix-archive-keyring.gpg` at the recorded `termux-app` source commit, so verification is anchored to the source-controlled key rather than trusting a key shipped only beside the signature. Fingerprint and hashes are recorded in [source-evidence.json](../catalogue/source-evidence.json). All 214 packages remain experimental because the latest device installation run did not complete and exact-hash-linked runtime/lifecycle evidence is still absent.

Curated workload groupings are published in [profiles.md](../catalogue/profiles.md) and defined in [profiles.json](../catalogue/profiles.json). They identify useful package selections for core development, native builds, Python development and version-control workflows. Profile membership is not a support promotion: each member retains the status shown in the full catalogue (currently experimental).

## 5. Ownership boundaries

- **Upstream package source:** `termux/termux-packages` owns upstream package build definitions/source at the pinned revision.
- **Distribution integration:** `od-prog/termux-app` owns custom app identity/prefix, package build integration, archive pipeline, APT repository and signing/publication mechanics.
- **Workstation curation:** this repository owns recommended profiles, package selection, support classifications, compatibility claims, evidence links and user-facing policy.

The 214 entries in this snapshot are derived from upstream `termux/termux-packages`; they are not represented as packages whose upstream source is maintained by this workstation repository. The custom-prefix distribution integration is maintained in `od-prog/termux-app`. A downstream package patch must record its repository/commit and patch scope before describing that package as downstream-maintained. Do not infer ownership from the .deb Maintainer field alone.

## 6. Security updates and routine refresh

These are operational targets, not a 24/7 response guarantee:

- Review relevant upstream security advisories and Termux package changes at least weekly.
- Triage critical/high severity fixes within 72 hours; target a validated update within 7 calendar days when upstream fixes and CI capacity permit.
- Review normal updates at least monthly and refresh the evidence snapshot for each workstation release candidate.
- Do not silently leave a vulnerable package labelled supported. If a fix cannot be delivered or validated, downgrade its status for the affected profile, explain why and link the advisory/issue.
- Repository trust and signing-key lifecycle remain owned by the app repository. This policy does not authorize key rotation or publication changes.

## 7. Package requests and review

A request should name the package, intended profile/use case, target ABI/prefix, expected dependencies and whether native Termux is preferred over PRoot. Reviewers should check repository availability/ownership, licensing, upstream activity, Android/bionic compatibility, architecture, dependency closure, payload paths and maintainer scripts; define package-specific runtime/lifecycle tests; and record the decision and evidence. Inclusion in an upstream build list does not confer support.

## 8. Deprecation and removal

- Announce planned deprecation in a tracked issue and release notes with reason, affected profiles and migration path.
- Where practical, give one workstation release cycle or 30 days' notice before removing a package from a curated profile.
- Security, licensing, supply-chain or data-loss risks may require immediate exclusion; document the reason and affected snapshot.
- Preserve historical catalogue snapshots and evidence references.
- Removing a package from a curated profile is not the same as deleting its archive from APT. Repository retention/removal is owned by the app repository and needs separate review.

## 9. Regeneration and validation

Obtain and extract the `custom-prefix-package-evidence-*` artifact from the exact successful package-build run. It must contain `provenance/`, `audits/`, `package-set-audit.json` and `SHA256SUMS`.

From the workstation repository root:

```sh
python3 scripts/generate_package_catalogue.py \\
  --evidence-dir /path/to/extracted-package-evidence
python3 scripts/validate_package_profiles.py
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The generator is deterministic for identical evidence, source-evidence metadata and classification files. It fails closed on missing/malformed metadata, duplicate package identities, package-set mismatch, invalid hashes, provenance/audit disagreement, non-PASS audits, wrong prefix/architecture, and checksum-manifest mismatch. It does not fetch artifacts or live APT metadata; obtain and verify those separately. The source-evidence manifest records artifact ZIP digests and exact run/commit references.


To verify a downloaded signed APT snapshot, check out the pinned app source commit and run the verifier against the snapshot files and its published keyring:

```sh
python3 scripts/verify_apt_publication.py \
  --inrelease /path/to/apt/dists/stable/InRelease \
  --release /path/to/apt/dists/stable/Release \
  --signature /path/to/apt/dists/stable/Release.gpg \
  --published-keyring /path/to/apt/custom-prefix-archive-keyring.gpg \
  --source-keyring /path/to/termux-app/scripts/ci/apt/custom-prefix-archive-keyring.gpg \
  --expected-keyring-sha256 2d88ea3144b0bf95c61323691a0b87ce891e8a90a1ac8249db71b3b8750fa6d7
```

The source keyring must come from the exact source commit recorded in `catalogue/source-evidence.json`; do not trust a key copied only from the same publication artifact.

Do not edit [catalogue/packages.csv](../catalogue/packages.csv) or [catalogue/README.md](../catalogue/README.md) by hand. Change [classification.json](../catalogue/classification.json) only with reviewed evidence-backed decisions, then regenerate both outputs.
