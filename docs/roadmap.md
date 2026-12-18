# Roadmap and delivery plan

> **Integrated project crosswalk:** The authoritative seven-gate and cross-repository mapping, installer M1–M5 crosswalk, live blockers, and AI/ESP32 assignments are maintained in [delivery-crosswalk.md](delivery-crosswalk.md). The M0–M5 headings below are the legacy workstation roadmap taxonomy; they are not the installer M1–M5 milestones.

This roadmap is the planning baseline. GitHub Issues are the executable work items; dependencies are explicit in each issue. The six phase headings below are logical milestones. If repository milestone creation is unavailable, use these phase labels in issue titles and this document until milestones can be added.

## M0 — Architecture and governance
1. Define device support matrix and project constraints.
2. Specify native Termux / PRoot-Distro environment boundaries.
3. Establish documentation, security, and evidence standards.

**Exit criteria:** supported baseline and non-goals are explicit; environment boundaries and validation policy are documented.

## M1 — Termux foundation
4. Document supported installation sources and add-on signing consistency.
5. Establish secure first-run setup, updates, and storage permissions.
6. Define workspace layout, backup boundaries, and shell baseline.

**Exit criteria:** clean installation can be prepared reproducibly without root; credentials and active repositories remain in private storage.

## M2 — Developer toolchain
7. Define and validate the core CLI toolchain.
8. Configure Python environments and project workflows.
9. Configure JavaScript/TypeScript, Rust, and native compilation workflows.

**Exit criteria:** sample projects build and run; package availability and limitations are recorded by device/ABI.

## M3 — Linux compatibility
10. Install and initialise Debian using PRoot-Distro.
11. Document filesystem, process, service, and package compatibility boundaries.
12. Define database and local-service patterns appropriate to Android.

**Exit criteria:** documented Debian setup works; unsupported kernel/system features are clearly identified.

## M4 — Workstation experience
13. Configure tmux and Neovim as the terminal-first workflow.
14. Evaluate optional Termux:X11 desktop mode.
15. Document optional Android integrations and background execution constraints.

**Exit criteria:** a usable terminal workflow exists; optional graphical and Android integrations are opt-in and tested.

## M5 — Validation and release
16. Create repeatable end-to-end workstation validation and benchmark suite.
17. Document backup, restore, troubleshooting, and device migration.
18. Publish a versioned workstation baseline with evidence and known limitations.

**Exit criteria:** a fresh setup can be reproduced and validated; release notes identify tested device/Android combinations and known gaps.

## Dependency policy

- M0 issues precede implementation decisions in M1–M5.
- M1 must be complete before toolchain installation is called reproducible.
- M2 native-toolchain results inform M3 decisions; do not duplicate tools in Debian without a compatibility reason.
- M4 desktop mode is optional and must not block terminal-first completion.
- M5 release claims must be backed by recorded test results on actual hardware.

## Definition of done

An issue is complete only when:
- its scope is implemented without silently expanding project capabilities;
- all listed acceptance criteria are met;
- commands and expected outputs are documented;
- tests are run on at least one identified device/Android configuration where hardware behavior matters;
- limitations, failures, and workarounds are recorded;
- no secrets or private user data are committed.
