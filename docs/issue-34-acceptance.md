# Issue #34 acceptance mapping

Issue: [#34 — Publish a curated package catalogue and package support policy](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/34)

| Acceptance criterion | Status in this change | Evidence / remaining work |
|---|---|---|
| Catalogue generated from repository metadata | **Implemented for build evidence and publication reconciliation** | The generator consumes provenance, archive audits, package-set audit and SHA256SUMS. The published gh-pages artifact confirms 214/214 pool archives match the Packages index and manifest. Eleven build-candidate hash differences are fully explained by the recorded runtime dependency repairs: added control metadata dependencies, unchanged data payloads, and exact original/repaired SHA-256 links. |
| Each package has version, architecture and support status | **Implemented** | 214 records: 199 aarch64, 15 all. All are conservatively experimental pending exact-archive runtime proof. |
| Compatibility with custom prefix is validated | **Archive-level validation complete; device-level validation partial** | All 214 archive payload audits pass for /data/data/com.termux.dev/files/usr with zero official-prefix occurrences; the signed APT snapshot and exact published hashes are reconciled. This is not runtime proof for all packages. Earlier device run #50687602634 covers a narrower set on an earlier artifact; latest run #51279359037 did not complete package installation. |
| Security update and deprecation policies documented | **Implemented as policy proposal** | Policy defines review cadence, triage/update targets, package request review, deprecation and removal. Targets are subject to maintainer capacity. |
| Users can distinguish maintained packages from upstream-only packages | **Implemented** | Each entry identifies termux/termux-packages as source and od-prog/termux-app as distribution integration; workstation_maintained is false for this evidence set. Downstream-maintained status requires explicit patch provenance. |

## Remaining before issue closure

- Focused GitHub Actions validation passed on code head `ac0181a89101d34cba1f1fc5e41e1e18f01a3c5b` in run [51336411367](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/actions/runs/51336411367): Python compilation and all 12 catalogue tests passed. The expanded workflow now also tests signature-verification and curated-profile tooling.
- Published `InRelease` and detached `Release.gpg` signatures now verify with `gpgv 2.4.7` against the keyring committed at the recorded `termux-app` source commit. Fingerprint and byte hashes are recorded in [source-evidence.json](../catalogue/source-evidence.json).
- Complete exact-hash-linked installation/runtime/lifecycle evidence before promoting any package to supported. The device-side work remains isolated to `od-prog/termux-app`; this workstation PR records the evidence but does not modify app/device workflows.
- Resolve and document the dpkg pyunbound disappearance anomaly before claiming clean transaction behavior for the affected installation path.
- Diagnose the interrupted device test; run #51279359037 remains incomplete and is not counted as a pass.
- Have maintainers review and accept the proposed security-update and deprecation targets.

Issue #34 and parent tracker #22 remain open until their acceptance criteria and dependencies are satisfied.
