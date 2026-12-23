# Cross-repository delivery crosswalk

**Snapshot date:** 2026-12-23  
**Purpose:** One evidence-based map of the workstation, custom Termux application, installer, local AI, and ESP32 work. This document reconciles existing work; it does not replace issue history or create a new delivery phase.

## 1. Authority and status rules

1. GitHub issues remain the executable scope and acceptance record. Do not create a second issue for work already represented by an existing issue.
2. The workstation phase trackers #21–#26 represent G1–G6. G7 is the cross-cutting validation, recovery, and release gate represented by the existing validation/release issues and the custom-app release gate.
3. Installer milestones M1–M5 are a separate implementation track. They feed G2 and G7; they are not five additional workstation gates.
4. The older `docs/roadmap.md` M0–M5 headings are a legacy workstation phase taxonomy. Their crosswalk is recorded below to avoid confusing them with installer M1–M5.
5. A merged PR, a passing unit test, or an archive audit is not automatically proof of end-to-end device acceptance. Close an issue only when its own acceptance criteria and required evidence are complete.
6. Optional AI, remote, desktop, Debian/PRoot, and hardware integrations must not become prerequisites for the minimal local workstation.
7. Preserve repository boundaries, upstream history, pinned revisions, package provenance, and the existing F-Droid Termux installation.

### How the repositories work together

- The workstation repository owns product requirements, G1–G7 issue acceptance, setup/workspace profiles, device support claims, and workstation-level release notes.
- The [custom app repository](https://github.com/od-prog/termux-app) owns the `com.termux.dev` application, bootstrap, custom-prefix packages, APT publication/signing, and app-level CI. It does not own the complete workstation acceptance claim.
- Workstation issues remain the product source of truth. Keep implementation details in the existing linked `termux-app` issues; cross-link those issues and PRs instead of copying their checklists into new issues.
- Each release handoff records the exact app commit, package-source revision, APK artifact/hash, APT publication run, device test run/artifact, and release-gate run. A branch merge alone does not transfer test evidence or prove the workstation profile.
- The app repository's APT guide links back to this crosswalk; this crosswalk links to app workflows and acceptance issues so status can be checked from either repository.

Status vocabulary:
- **Proven:** the stated behavior has a linked, reproducible result.
- **Partial:** some acceptance evidence exists, but at least one required criterion remains.
- **Blocked:** a concrete prerequisite or failed acceptance test prevents completion.
- **Pending:** implementation or validation has not yet produced evidence.
- **Unknown:** not inspected or not established; do not infer completion.

## 2. Repository ownership

| Repository / dependency | Owns | Does not own |
|---|---|---|
| [`od-prog/Termux-as-a-mobile-Linux-development-workstation`](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation) | Product integration, installer orchestration, profiles, workspace, services, mobile UX, AI/hardware integrations, compatibility tests, docs, and release evidence | A second copy of the Termux application or upstream package framework |
| [`od-prog/termux-app`](https://github.com/od-prog/termux-app) | Custom `com.termux.dev` APK, app identity, custom prefix/bootstrap, custom-prefix package artifacts, APT repository, signing, APK integration, and app-level CI | Workstation product profiles and the whole workstation roadmap |
| `termux/termux-packages` | Upstream package build framework and source dependency, pinned per build evidence | Workstation-specific product governance |
| Ollama / OpenCode / llama.cpp / ESP32 toolchains | External integrations selected and validated by the workstation | New forks or mandatory base dependencies unless evidence requires them |

The package source revision recorded in the December 17 package-provenance evidence is `4ab6d15787bd8e7bf697f78e73c008bad0037c55`. Releases must record the exact source revision actually used.

## 3. Seven delivery gates

| Gate | Outcome | Existing workstation issue mapping | Cross-repository dependencies |
|---|---|---|---|
| **G1 — Termux foundation** | Independently installable ARM64 app, custom identity/prefix, bootstrap, side-by-side safety, and reproducible APK CI | #1–#5, #19, #21, #27–#29 | `termux-app` source/build and custom-prefix APK work |
| **G2 — Package distribution** | Custom-prefix package builds, signed APT repository, client trust, install/upgrade/rollback, and package evidence | #22, #30–#34 | `termux-app` #13, #15–#20, #23; installer M1–M3 |
| **G3 — Developer toolchain** | Validated CLI, Python, JS/TS, Rust, C/C++, Git, project profiles, and templates | #23, #7–#9, #35–#38 | G2 package availability; AI agent #47 depends on #37/#38 |
| **G4 — Linux and local services** | Optional Debian/PRoot, database/API profiles, process/service lifecycle and recovery | #24, #10–#12, #39–#40 | G2 packages and G3 toolchains; AI sessions integrate with #39 |
| **G5 — Mobile workstation experience** | Terminal-first UX, optional desktop/Android integrations, keyboard/display support, resource visibility | #25, #13–#15, #41–#42 | AI task interface/optional voice in #47 must respect #15 and Android lifecycle |
| **G6 — Advanced integrations** | Remote development/builds, evidence-based container evaluation, optional local AI agent, ESP32 development | #26, #43–#48 | G3 toolchains, G4 lifecycle, G5 interaction, G1/G2 foundation |
| **G7 — Validation, recovery and release** | Fresh-install validation, backups/restores, provenance, release gate, documented supported configurations | #16–#18, #29 and cross-gate acceptance; `termux-app` #20 | Installer M4–M5; G1/G2 evidence is mandatory before workstation-ready release |

### New capabilities and their assigned gates

- Local model/provider architecture and privacy contract: **G6**, existing #46.
- Autonomous coding agent with Ollama/provider adapter and OpenCode candidate: **G6**, new #47. Its prerequisites are G3 (#37/#38), G4 (#39), G5/Android constraints (#15), and secure Git (#36).
- ESP32 firmware development, device communication, controlled flashing and agent tools: **G6**, new #48. It depends on #47 and G3/G4 prerequisites (#38/#39).
- Voice input/output is an optional G5 interaction capability, not a new gate; it must be permission-gated and must not imply always-on background microphone access.
- Local Ollama is preferred when running on a reachable computer/LAN host. Do not assume the Ollama server runs natively in Android/Termux. On-device inference is a separate compatibility path (for example, llama.cpp) and must be proven on the target device.
- The base workstation must remain useful with AI disabled and without downloading a model.

## 4. Installer milestones M1–M5 crosswalk

These are installer milestones, not the legacy workstation M1–M5 headings.

| Installer milestone | Responsibility | Gate mapping | Evidence/status at snapshot |
|---|---|---|---|
| **M1 — Installer audit** | Written contract for inputs, validation, failure cases, safe defaults and no hidden Git-only assumptions | G2, G7 | **Proven per prior installer audit.** Preserve the audit contract and test cases. |
| **M2 — Generic package support** | Accept and validate package bundles beyond a single hard-coded Git package | G2 | **Partial.** Git package closure and on-device Git install were proven; generic bundle behavior still needs complete acceptance evidence. |
| **M3 — Second-package/Coreutils proof** | Prove a second package and its dependencies, maintainer scripts, runtime, and prefix isolation | G2 | **Proven for the recorded package scope.** Coreutils proof passed in run 49655161274; app issue #23 is closed with its evidence. This does not claim every package or installer recovery path is validated. |
| **M4 — Recovery** | Interrupted install/update, rollback, repair and restore behavior | G2, G7 | **Pending.** Do not infer recovery completion from successful installation. |
| **M5 — CI and release automation** | Repeatable installer validation, artifact provenance, acceptance workflow and release gating | G7 | **App-level acceptance proven.** Signed publication, release gate, and clean-device install/upgrade runs passed (see the dated evidence register below). Workstation-wide backup/restore and full profile validation remain separate G7 work. |

## 5. Legacy workstation roadmap M0–M5 crosswalk

The existing `docs/roadmap.md` contains a separate six-part taxonomy. Keep it for historical traceability, but use G1–G7 as the integrated product gates.

| Legacy heading | Existing focus | Integrated gate |
|---|---|---|
| M0 — Architecture/governance | Device matrix, environment boundaries, evidence and security standards | G1 cross-cutting |
| M1 — Termux foundation | Install source, first-run setup, workspace and shell | G1 |
| M2 — Developer toolchain | CLI, Python, JS/TS, Rust and native compilation | G3 |
| M3 — Linux compatibility | Debian/PRoot and service/database boundaries | G4 |
| M4 — Workstation experience | tmux/Neovim, optional X11, Android integrations | G5; specialized integrations may enter G6 |
| M5 — Validation and release | End-to-end suite, backup/restore, versioned baseline | G7 |

## 6. Cross-repository issue register

### Workstation repository

| Issue(s) | Gate | Role / status |
|---|---|---|
| #1–#5 | G1 | Device support, architecture, security, installation and first-run contracts |
| #19, #21, #27–#29 | G1 | Upstream fork, foundation tracker, app identity, bootstrap and APK CI |
| #20 | G1 | Duplicate of #19; closed as duplicate on 2026-12-18, preserving history |
| #22, #30–#34 | G2 | Package distribution tracker, repository design, builds, signing, client lifecycle and catalogue |
| #6–#9, #35–#38 | G3 | Workspace, core tools, language profiles and templates |
| #10–#12, #24, #39–#40 | G4 | PRoot/Linux compatibility, services, database/API lifecycle |
| #13–#15, #25, #41–#42 | G5 | Terminal UX, Android integration, optional desktop, input and resource monitoring |
| #26, #43–#48 | G6 | Advanced integration tracker, SSH, remote build, container evaluation, AI design/agent and ESP32 |
| #16–#18 | G7 | End-to-end validation, recovery documentation and versioned release |

### Custom Termux application repository

| Issue / PR | Gate | Role / status |
|---|---|---|
| Issues #13, #15–#20 | G2/G7 | Closed after the linked package, signing, APK integration, clean-device, and release-gate evidence passed; use each issue's evidence comments as the detailed acceptance record |
| Issue #14 | G2 | Upstream package-prefix audit; closed |
| Issue #23 | G2 | Coreutils installation/runtime proof; closed after the recorded ARM64 proof |
| PR #24 | G2 | Closed unmerged as superseded; package/archive work was carried into the validated release tree |
| PR #26 | G2/G7 | Closed unmerged as superseded; its signed APT/release work is present on `master` through PR #35 |
| PR #28–#29 | G2/G7 | Merged clean-device artifact and workflow corrections |
| PR #35 | G1/G2/G7 | Merged validated release tree into `master`, preserving master-side commits |

## 7. Verified integration status and evidence — 2026-12-21

### App and package foundation (G1/G2)

**Owner:** [`od-prog/termux-app`](https://github.com/od-prog/termux-app). Its `master` includes the validated release tree at merge commit [c9d67a9](https://github.com/od-prog/termux-app/commit/c9d67a9b818f3e97c05a001c6247042436c9692d). The app repository owns the APK/bootstrap, custom-prefix package archives, signed APT repository, and app-level acceptance workflows. The workstation repository owns product-level profiles and claims about a complete development workstation.

Recorded release evidence for app candidate `1a6c1efd25969c9397ee96253ed793f5b6ff98dd`:

- APK build [50428110334](https://github.com/od-prog/termux-app/actions/runs/50428110334) passed.
- ARM64 package archive/provenance build [50446867914](https://github.com/od-prog/termux-app/actions/runs/50446867914) passed.
- Signed APT publication [50447635430](https://github.com/od-prog/termux-app/actions/runs/50447635430) passed.
- App release gate [50651358248](https://github.com/od-prog/termux-app/actions/runs/50651358248) passed.
- Clean-device acceptance [50687602634](https://github.com/od-prog/termux-app/actions/runs/50687602634) passed on TECNO KM5 / Android 15 / ARM64. It installed clang, git, python, make, and cmake; checked executable behavior and prefix paths; and proved a genuine Git downgrade-to-upgrade transition (`2.56.1-1~downgradeproof` → `2.56.1-1`, with APT reporting `1 upgraded`). Device report artifact 17391148704 has SHA-256 `ea38084dcd0efb8c654a63f603908b8931b1190b9e57cc6c0141bb113e163ea8`.

The device run used the APK from run 50428110334 and the device-test script at `fix/genuine-upgrade-proof-20261221` commit `bda031b`; its reusable workflow was loaded from `termux-app` master at `905dc31`. Preserve these refs when citing or reproducing the evidence. The evidence proves the app/package acceptance scope, not every workstation capability.

### Current cross-repository handoff

The earlier app acceptance blockers #13 and #19 and release gate #20 were closed against their own release candidate and remain historical evidence for that candidate. Do not generalize those passes to later package artifacts: package build run [51059921234](https://github.com/od-prog/termux-app/actions/runs/51059921234) produced the 214-package evidence set used by workstation issue #34, while the later device run [51279359037](https://github.com/od-prog/termux-app/actions/runs/51279359037) did not complete the requested package installation. Its diagnostic artifact [17640838614](https://github.com/od-prog/termux-app/actions/runs/51279359037/artifacts/17640838614) shows APT stopped during the libllvm download after libcompiler-rt; ADB shell status was 255, no dpkg unpack or installed-package report was produced, and the cause remains unknown.

Workstation issue #34 now has draft PR [#53](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/pull/53) on branch `docs/34-package-catalogue-policy`. It adds a provenance-generated 214-row catalogue, four curated workload profiles, support policy, publication-repair reconciliation, and source-anchored APT signature verification. The published APT artifact [run 51263884779](https://github.com/od-prog/termux-app/actions/runs/51263884779) reconciles 214/214 pool archives to the signed index and manifest; the InRelease and detached Release signatures verify against the keyring committed at the recorded app source revision. Workstation CI [run 51338964946](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/actions/runs/51338964946) passed 23 tests, profile validation, and generated-profile freshness. All 214 catalogue entries remain experimental pending exact-published-hash installation, runtime and lifecycle evidence.

The device diagnostic remains app-repository work. Keep any correction to the ADB/device test workflow isolated in `od-prog/termux-app`; do not duplicate it in the workstation repository. The workstation should consume its resulting run/artifact evidence and keep package support claims conservative.

Historical failures (including run 50139325106's bootstrap `apt-get check` failure and earlier artifact/runner failures) remain useful diagnostic history, but are superseded by the later passing run. Do not present them as current blockers.
## 8. AI and physical-computing implementation sequence

1. Complete the G2 clean-device bootstrap/package acceptance before treating the custom package environment as a validated base.
2. Complete #46's provider/privacy architecture decision. Local Ollama on a LAN host and on-device inference are separate deployment paths.
3. Validate G3/G4 prerequisites (#37–#39) and test OpenCode in the actual custom Termux environment.
4. Implement #47 with workspace-scoped tools, controlled terminal execution, persistent task state, approvals and auditability.
5. Implement #48 on one documented ESP32 board, proving toolchain, serial/wireless communication, flashing approval and hardware safety.
6. Add optional voice/mobile controls through G5 (#15/#25), without promising always-on Android background execution.
7. Validate all optional profiles independently under G7; keep the minimal workstation functional without AI or hardware components.

## 9. Governance decisions

- No new delivery gate or replacement roadmap is created.
- Workstation issue #19 remains the canonical upstream-fork issue; duplicate workstation #20 is closed as duplicate. Custom-app issues #13/#19 and release gate #20 are separate trackers and are closed based on their own evidence.
- Workstation #43 now depends on #36 (secure Git/SSH/GitHub workflows), not on itself.
- Existing AI design issue #46 is retained and clarified.
- New AI agent #47 and ESP32 #48 are assigned to existing G6.
- Do not close parent trackers or release gates merely because child PRs merged; use the acceptance evidence specified by each issue.
- Preserve the custom APK, package archives, signed APT repository, provenance, on-device Git proof, and all prior run artifacts.
- Keep the two repositories linked through exact issue, commit, workflow-run, and artifact references; do not copy or silently reinterpret their acceptance criteria.
