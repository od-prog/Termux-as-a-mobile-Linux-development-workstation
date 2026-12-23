# Generated custom-prefix package catalogue

> Generated from the termux-app package evidence artifact. Do not edit the CSV by hand; regenerate it with scripts/generate_package_catalogue.py.

- Build run: [51059921234](https://github.com/od-prog/termux-app/actions/runs/51059921234)
- App commit: [c9c2034600bd0a854c21cc9080883d2790c64d2c](https://github.com/od-prog/termux-app/commit/c9c2034600bd0a854c21cc9080883d2790c64d2c)
- Upstream package source: [4ab6d15787bd8e7bf697f78e73c008bad0037c55](https://github.com/termux/termux-packages/commit/4ab6d15787bd8e7bf697f78e73c008bad0037c55)
- Custom prefix: /data/data/com.termux.dev/files/usr
- Package records: **214**
- Published APT snapshot: **214/214 pool archives match the Packages index and publication manifest; 11 build-candidate hash differences are explained by recorded dependency repairs**

| Status | Count |
|---|---:|
| experimental | 214 |
| supported | 0 |
| unavailable | 0 |
| unsupported | 0 |

The complete package/version/architecture/dependency/archive-checksum list is [packages.csv](packages.csv). Each row also identifies the upstream source repository/revision, whether the workstation itself maintains that package, and the distribution-integration repository.

The 11 build-candidate hash differences are intentional publication-time dependency repairs: the APT pipeline adds missing runtime dependencies to each package's control metadata without changing its data payload. The catalogue records both `build_candidate_sha256` and the exact published `archive_sha256`, and its `depends` field reflects the published package metadata. The published pool, Packages index and manifest reconcile for all 214 archives; 214 post-repair audits pass. All entries remain experimental because exact-hash-linked device installation, runtime and lifecycle evidence is still incomplete. The published InRelease and detached Release signatures both verify with `gpgv`; the published keyring bytes match the keyring committed at the recorded `termux-app` source commit. Signature, keyring and artifact hashes are recorded in [source-evidence.json](source-evidence.json). See [source-evidence.json](source-evidence.json) for artifact identities and all 11 repair records.

See [package support policy](../docs/package-support-policy.md) for status definitions, evidence thresholds, ownership, lifecycle and limitations.
