# Issue #34 acceptance mapping

Issue: [#34 — Publish a curated package catalogue and package support policy](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/34)

| Acceptance criterion | Status in this change | Evidence / remaining work |
|---|---|---|
| Catalogue generated from repository metadata | **Implemented for build-evidence snapshot** | The generator consumes per-package provenance, archive audits, package-set audit and SHA256SUMS from the app build artifact. Entries are not hand-authored. Reconcile the candidate against a specific signed APT publication before claiming that exact candidate is published. |
| Each package has version, architecture and support status | **Implemented** | 214 records: 199 aarch64, 15 all. All are conservatively experimental pending exact-archive runtime proof. |
| Compatibility with custom prefix is validated | **Partial** | All 214 archive payload audits pass for /data/data/com.termux.dev/files/usr with zero official-prefix occurrences. This is archive compatibility evidence, not device runtime proof for all packages. Earlier device run #50687602634 covers a narrower set on an earlier artifact; latest run #51279359037 did not complete package installation. |
| Security update and deprecation policies documented | **Implemented as policy proposal** | Policy defines review cadence, triage/update targets, package request review, deprecation and removal. Targets are subject to maintainer capacity. |
| Users can distinguish maintained packages from upstream-only packages | **Implemented** | Each entry identifies termux/termux-packages as source and od-prog/termux-app as distribution integration; workstation_maintained is false for this evidence set. Downstream-maintained status requires explicit patch provenance. |

## Remaining before issue closure

- Run the generator/tests in CI on the PR and review the generated output.
- Reconcile all 214 records against the exact signed APT Packages index and published archive hashes for the intended release snapshot. A cmake 4.5.1 hash mismatch is already known between the current build artifact and visible gh-pages index.
- Complete exact-hash-linked installation/runtime/lifecycle evidence before promoting packages to supported.
- Resolve and document the dpkg pyunbound disappearance anomaly before claiming clean transaction behavior for the affected installation path.
- Complete diagnosis of the interrupted device test; do not count run #51279359037 as a pass.
- Have maintainers review and accept the proposed security-update and deprecation targets.

Issue #34 and parent tracker #22 remain open until their acceptance criteria and dependencies are satisfied.
