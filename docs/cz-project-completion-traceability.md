# CZ Project Completion Traceability

Status as of 2027-01-02. This is evidence-based and does not authorize device installation or PR merges.

## Dependency and release gates

| Gate | Implementation | Responsible | Tests/evidence | Status |
|---|---|---|---|---|
| G6 native inference | PR #48, `milestone/g6-arm64-inference-poc` | Direct integration lead; GitHub Copilot coding agent unavailable | ARM64 API 35 emulator; real llama.cpp model load; streaming; cancellation; unload/reload; memory/thermal reports | BLOCKED — prior head cancelled at emulator boot, workflow reliability fix committed but a fresh hosted run is pending/approval |
| G6 candidate APK | PR #49, `g6-cz-update-candidate` | Direct integration lead | Workflow pass; APK SHA-256 `4618e65f4b61efa2c2afdd5de8387d571c241c4e4f1a97497cd628f939818311`; signer SHA-256 `b6da01480eefd5fbf2cd3771b8d1021ec791304bdd6c4bf41d3faabad48ee5e1` | VERIFIED/OFFLINE — merge blocked until explicit authorization |
| G5 workstation | PR #43, `milestone/g5-terminal-keyboard-validation` | Direct integration lead; GitHub Copilot coding agent unavailable | Unit suite passed host setup previously; fresh ARM64 API 35 emulator run blocked by hosted workflow approval | BLOCKED — ARM64 API 35 acceptance not complete |
| G2 diagnostics | PR #41, `milestone/g2-readonly-device-diagnostics` | Direct integration lead | Bash syntax and destructive-command scan passed locally | IMPLEMENTED — physical-device evidence human-required |
| G1 branding | PR #40, `feat/cz-branding-android` | Direct integration lead | Existing PR implementation; offline package checks retained | PENDING FINAL REVIEW |
| G6 optional preflight | PR #46, `milestone/g6-optional-local-ai-remote-dev` | Direct integration lead | 6 local preflight unit tests passed; JSON report generated | VERIFIED |
| G7 release QA | PR #47, `milestone/g7-release-signing-continuity` | Direct integration lead | 4 signing tests and 6 backup/restore tests passed; hosted checks pass | VERIFIED |

## Issue traceability

| Issue | Implementation PR/commit | Responsible | Tests/evidence | Status |
|---|---|---|---|---|
| #48 ESP32 | PR #48 foundation only; hardware work remains separate | Direct integration; hardware not authorized | None for ESP32 hardware | Open/blocked |
| #47 autonomous coding agent | PR #46 preflight; PR #47 recovery; native agent foundation remains G6 gate | Direct integration | Preflight unit tests pass | Open/blocked by G6 |
| #46 optional AI privacy | PR #46 | Direct integration | 6 unit tests pass; loopback-only preflight | Implemented, human release review pending |
| #45 containers/build isolation | PR #49/PR #48 build lanes | Direct integration | APK and native build workflows | Open/partial |
| #44 remote build worker | PR #46 SSH preflight | Direct integration | Loopback-only SSH parsing/probe design | Open/not verified |
| #43 secure remote development | PR #46 | Direct integration | SSH preflight tests | Open/not verified |
| #42 resource monitoring | PR #43 | Direct integration | G5 dashboard Android tests; emulator acceptance pending | Open/blocked by G5 |
| #41 keyboard/display | PR #43 | Direct integration | G5 workflow and instrumentation tests; emulator acceptance pending | Open/blocked by G5 |
| #40 local database/API | PR #43/PR #39 design | Direct integration | No hosted evidence yet | Open/not implemented |
| #39 local services lifecycle | PR #43 service instrumentation; PR #41 diagnostics | Direct integration | G5 diagnostics and read-only scripts | Open/partial |
| #38 toolchain profiles | PR #46; PR #48 build toolchain | Direct integration | Workflow build evidence | Open/partial |
| #37 file navigation/editor | PR #43 terminal | Direct integration | Terminal unit/instrumentation tests pending ARM64 acceptance | Open/blocked by G5 |
| #36 Git/SSH | PR #46 | Direct integration | SSH preflight tests | Open/partial |
| #35 workspace profiles | PR #49/PR #43 environment scripts | Direct integration | Package workflow evidence | Open/partial |
| #33 package install/upgrade/rollback | PR #47 and PR #49 | Direct integration | 6 backup/restore tests; candidate workflow pass | Open/partial |
| #32 signed APT metadata | PR #47 | Direct integration | Signing continuity tests pass | Open/partial |
| #31 ARM64 reproducible packages | PR #48/PR #49 | Direct integration | Candidate ARM64 contents pass; G6 build evidence pending | Open/blocked by G6 |
| #30 custom APT architecture | PR #49/PR #47 | Direct integration | Identity and signer evidence pass | Open/partial |
| #26 P6 umbrella | Child issues #43-#48 | Direct integration | Child evidence table | Open; children incomplete |
| #25 P5 umbrella | PR #43, PR #47 | Direct integration | G5 pending; G7 local tests pass | Open; children incomplete |
| #24 P4 umbrella | Child issues #39-#40 | Direct integration | Partial diagnostics/lifecycle evidence | Open; children incomplete |
| #23 P3 umbrella | Child issues #35-#38 | Direct integration | Partial implementation evidence | Open; children incomplete |
| #22 P2 umbrella | PR #49/PR #47/PR #41 | Direct integration | Candidate and signing evidence pass | Open; children incomplete |
| #21 P1 umbrella | PR #40/PR #41/PR #43/PR #49 | Direct integration | Identity and diagnostics evidence | Open/partial |
| #19 upstream fork | PR #40/PR #43/PR #48/PR #49 | Direct integration | Repository/PR history and branch evidence | Open/partial |
| #18 baseline/release evidence | PR #47/PR #49 | Direct integration | Candidate artifact and signing evidence | Open/blocked by G6/G5 |
| #17 backup/restore | PR #47 | Direct integration | 6 backup/restore tests pass | Open/implementation verified; human migration evidence pending |
| #16 end-to-end validation | PR #43/PR #48/PR #49/PR #47 | Direct integration | G5/G6 emulator gates pending | Open/blocked |
| #15 Android integration constraints | PR #43/PR #48 | Direct integration | Instrumentation/workflow evidence pending | Open/blocked |
| #14 Termux:X11/XFCE | No implementation PR | Unassigned | No evidence | Open/not implemented |
| #13 tmux/Neovim | No implementation PR | Unassigned | No evidence | Open/not implemented |
| #12 database/local-service patterns | PR #43/PR #41 | Direct integration | No hosted evidence yet | Open/not implemented |
| #11 PRoot limits | PR #43/PR #49 | Direct integration | Package/proot workflow evidence | Open/partial |
| #10 PRoot-Distro setup | PR #43/PR #49 | Direct integration | Custom-prefix bootstrap evidence | Open/partial |
| #9 JS/TS/Rust/native | PR #48/PR #49 | Direct integration | Native build/candidate workflow evidence | Open/partial |
| #8 Python environments | PR #46/PR #47 | Direct integration | Python test evidence pass | Open/partial |
| #7 core CLI toolchain | PR #41/PR #43 | Direct integration | Diagnostics and terminal evidence | Open/partial |
| #6 workspace layout/backup | PR #47/PR #49 | Direct integration | Backup tests and candidate identity | Open/partial |
| #5 first-run setup | PR #41/PR #43/PR #49 | Direct integration | Diagnostics and package evidence | Open/partial |
| #4 installation sources | PR #40/PR #41 | Direct integration | Identity/safety evidence | Open/partial |
| #3 docs/security standards | PR #47 and repository docs | Direct integration | Safety and signing evidence | Open/partial |

## Agent availability

GitHub Copilot cloud-agent assignment was checked through both repository `suggestedActors` APIs and the agent tasks API. `copilot-swe-agent` was not available to assign, and no agent tasks existed. Therefore the implementation work above was performed directly by the Engineering Integration Lead. No GitHub agent username or branch can be recorded as an actual assignee until the repository/session exposes that mechanism.

## Safety and human approvals

- PR #49 must not be merged without explicit user authorization.
- No candidate APK may be installed on a phone.
- Official `com.termux` and the existing CZ installation must remain untouched.
- The custom prefix remains `/data/data/com.termux.dev/files/usr`.
- The established CZ signing identity must not be rotated.
