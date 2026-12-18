# Cross-repository delivery crosswalk

**Snapshot date:** 2026-12-18  
**Purpose:** One evidence-based map of the workstation, custom Termux application, installer, local AI, and ESP32 work. This document reconciles existing work; it does not replace issue history or create a new delivery phase.

## 1. Authority and status rules

1. GitHub issues remain the executable scope and acceptance record. Do not create a second issue for work already represented by an existing issue.
2. The workstation phase trackers #21–#26 represent G1–G6. G7 is the cross-cutting validation, recovery, and release gate represented by the existing validation/release issues and the custom-app release gate.
3. Installer milestones M1–M5 are a separate implementation track. They feed G2 and G7; they are not five additional workstation gates.
4. The older `docs/roadmap.md` M0–M5 headings are a legacy workstation phase taxonomy. Their crosswalk is recorded below to avoid confusing them with installer M1–M5.
5. A merged PR, a passing unit test, or an archive audit is not automatically proof of end-to-end device acceptance. Close an issue only when its own acceptance criteria and required evidence are complete.
6. Optional AI, remote, desktop, Debian/PRoot, and hardware integrations must not become prerequisites for the minimal local workstation.
7. Preserve repository boundaries, upstream history, pinned revisions, package provenance, and the existing F-Droid Termux installation.

Status vocabulary:
- **Proven:** the stated behavior has a linked, reproducible result.
- **Partial:** some acceptance evidence exists, but at least one required criterion remains.
- **Blocked:** a concrete prerequisite or failed acceptance test prevents completion.
- **Pending:** implementation or validation has not yet produced evidence.
- **Unknown:** not inspected or not established; do not infer completion.

## 2. Repository ownership

| Repository / dependency | Owns | Does not own |
|---|---|---|
| `od-prog/Termux-as-a-mobile-Linux-development-workstation` | Product integration, installer orchestration, profiles, workspace, services, mobile UX, AI/hardware integrations, compatibility tests, docs, and release evidence | A second copy of the Termux application or upstream package framework |
| `od-prog/termux-app` | Custom `com.termux.dev` APK, app identity, custom prefix/bootstrap, custom-prefix package artifacts, APT repository, signing, APK integration, and app-level CI | Workstation product profiles and the whole workstation roadmap |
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
| **M3 — Second-package/Coreutils proof** | Prove a second package and its dependencies, maintainer scripts, runtime, and prefix isolation | G2 | **Partial.** Coreutils proof run 49655161274 passed in an isolated ARM64 Termux-compatible environment; `termux-app` issue #23 remains open for the standalone inspection report and dedicated regression tests. |
| **M4 — Recovery** | Interrupted install/update, rollback, repair and restore behavior | G2, G7 | **Pending.** Do not infer recovery completion from successful installation. |
| **M5 — CI and release automation** | Repeatable installer validation, artifact provenance, acceptance workflow and release gating | G7 | **Partial.** Signed APT publication/provenance and release-gate implementation exist; clean-device acceptance and workstation-ready release evidence remain incomplete. |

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
| Issue #13 | G2 | Umbrella custom-prefix APT release blocker; keep open until all linked acceptance evidence passes |
| Issue #14 | G2 | Upstream package-prefix audit; closed |
| Issue #15 | G2 | Custom-prefix package archives; open |
| Issue #16 | G2 | APT repository generation; open |
| Issue #17 | G2 | APT metadata signing/trust; open |
| Issue #18 | G2 | Custom APK APT-source integration; open |
| Issue #19 | G2 | Clean-device APT install/dependency/upgrade acceptance; open |
| Issue #20 | G7 | Release gate against incompatible archives/repository drift; open and distinct from workstation #20 |
| Issue #23 | G2 | Coreutils installation/runtime proof; open for remaining report and regression-test evidence |
| PR #24 | G2 | Custom-prefix package archive/install proof; open |
| PR #26 | G2/G7 | Signed APT publication, APK integration and release gate; open and stacked on PR #24's proof branch |
| PRs #30–#33 | G2 | Merged fixes for device HOME path, bootstrap dpkg split-package filtering, and isolated proof-branch build triggers |

## 7. Verified blocker register — 2026-12-18

### B1 — Fresh bootstrap/device acceptance (G2)

**Owner:** `od-prog/termux-app`, issue #19; umbrella #13.

Verified sequence:
- The exact APK artifact download and checksum verification succeeded.
- The custom APK installed on the TECNO KM5 (Android 15, ARM64).
- `apt-get update` succeeded against the signed custom repository.
- Run [50139325106](https://github.com/od-prog/termux-app/actions/runs/50139325106) then failed at `apt-get check`: bootstrap dpkg status registered optional `dpkg-perl` without its `clang` dependency.
- PR #30 corrected the Termux HOME path.
- PR #31 merged a guarded filter for unrequested `dpkg-perl` and `dpkg-scanpackages` bootstrap subpackages.
- PRs #32 and #33 merged support for isolated proof branches to invoke the full bootstrap/APK build.

**Current next action:** rebuild the full bootstrap/APK from pinned inputs with the PR #31 fix; inspect dpkg status/dependency consistency; rerun the clean-device workflow using that exact APK. Then prove `apt-get check`, installation of clang/git/python/make/cmake, executable checks, package upgrade, custom-prefix path isolation, and official Termux non-interference.

The earlier runner-registration, artifact-download and HOME-path failures are not the current primary blocker: the later device run reached the phone and passed those steps. Do not repeat stale instructions to register a runner without new evidence that the runner is unavailable.

### B2 — Workstation-ready release gate (G7)

**Owner:** `od-prog/termux-app`, issue #20.

Package provenance run 49904620841 reported 214 passing package provenance/audit records and no unresolved dependency clauses. APT publication run 49950732314 published signed repository evidence. However, the clean-device acceptance in #19 is incomplete, and the workstation-ready release gate has not been demonstrated. Keep #20 open.

### B3 — Coreutils proof documentation/tests (G2)

**Owner:** `od-prog/termux-app`, issue #23.

Coreutils proof run 49655161274 passed in an isolated ARM64 Termux-compatible environment and exercised custom-prefix utilities before and after official-prefix quarantine. The issue remains open for the standalone inspection report and dedicated regression tests. Do not describe the issue as fully closed.

### B4 — CI dependency throttling (supporting reliability issue)

The standard app CI unit-test job 50146339200 failed while resolving Maven Central dependencies with HTTP 429 responses; the Build and Gradle Wrapper jobs on the same merge commit succeeded. Track this separately from the device APT failure: it is dependency-fetch/CI reliability, not proof of a package-prefix defect.

### B5 — Stacked package/APT pull requests

PR #26 currently targets the `proof/custom-prefix-package-archives` branch used by PR #24, rather than `master`. Preserve this dependency and do not merge PR #26 as though it were an independent master-targeted change. Reconcile PR #24 first, then retarget or merge the APT work deliberately. The 84 inline review threads inspected on PR #26 were all resolved at this snapshot.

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
- Workstation issue #19 remains the canonical upstream-fork issue; duplicate workstation #20 is closed as duplicate. Custom-app issue #20 remains open as the release gate.
- Workstation #43 now depends on #36 (secure Git/SSH/GitHub workflows), not on itself.
- Existing AI design issue #46 is retained and clarified.
- New AI agent #47 and ESP32 #48 are assigned to existing G6/P6.
- Do not close parent trackers or release gates merely because child PRs merged; use the acceptance evidence specified by each issue.
- Preserve the custom APK, package archives, signed APT repository, provenance, on-device Git proof, and all prior run artifacts.
