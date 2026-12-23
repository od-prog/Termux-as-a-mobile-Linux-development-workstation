# Termux as a Mobile Linux Development Workstation

Build, configure, document, and validate a practical Linux development workstation on Android using [Termux](https://github.com/termux/termux-app), optional PRoot-Distro, and carefully selected Android integrations.

## Vision

Turn an Android phone into a reproducible development environment for:
- Python, JavaScript/TypeScript, Rust, and C/C++ development
- Git, GitHub, SSH, and remote development
- Local web/API development and lightweight databases
- Linux userland compatibility through Debian in PRoot
- Optional graphical desktop and Android device integration
- Lightweight AI experimentation and remote AI/GPU workflows

This project does **not** aim to replace a full Linux PC or promise unsupported Android kernel, GPU, Docker, or virtualization capabilities.

## Design principles

1. **Native Termux first.** Prefer packages running directly in Termux for performance and simplicity.
2. **PRoot only when justified.** Use a Linux distribution for compatibility gaps, not as a duplicate toolchain.
3. **No root requirement.** The baseline workstation must work on an unrooted Android device.
4. **Reproducibility.** Document exact commands, package choices, assumptions, and verification results.
5. **Evidence over claims.** Every capability must be tested on a documented device/Android configuration.
6. **Safe by default.** Protect credentials, use least privilege, and distinguish private Termux storage from shared Android storage.
7. **Incremental delivery.** Every phase should leave behind a usable environment.

## Target architecture

- **Host:** Android
- **Primary environment:** Termux native packages and shell
- **Compatibility environment:** Optional Debian via PRoot-Distro
- **Workspace:** Git repositories under Termux private home
- **Interface:** Terminal-first (tmux + Neovim); optional Termux:X11 desktop
- **Integration:** Optional Termux:API, Boot, Widget, and Styling add-ons
- **Remote capability:** SSH and Git-based workflows; remote compute for demanding workloads

## Roadmap

| Phase | Focus | Exit outcome |
|---|---|---|
| M0 | Architecture and governance | Scope, support policy, and reproducible design agreed |
| M1 | Termux foundation | Secure, updated base environment and workspace |
| M2 | Developer toolchain | Verified language runtimes, compilers, Git, and SSH |
| M3 | Linux compatibility | Documented Debian/PRoot setup and limitations |
| M4 | Workstation experience | Terminal workflow and optional desktop/device integrations |
| M5 | Validation and release | End-to-end evidence, recovery guide, and versioned release |

See [docs/roadmap.md](docs/roadmap.md) for issue sequencing and phase exit criteria. See [the cross-repository delivery crosswalk](docs/delivery-crosswalk.md) for ownership, evidence, and current handoffs with the custom app repository.

## Custom-prefix package catalogue

The workstation's separate custom-prefix package inventory, curated workload profiles, and support policy are published in the [package catalogue](catalogue/README.md), [curated profiles](catalogue/profiles.md), and [support policy](docs/package-support-policy.md). The current snapshot targets `com.termux.dev` on ARM64 Android; all 214 package records are experimental until exact-published-hash device installation, runtime, and lifecycle evidence is available. This catalogue does not imply compatibility with the official `com.termux` prefix.

## Getting started

The project is under staged implementation. Some foundations and package evidence are available, but the complete workstation installer and all device profiles are not yet universally validated. Do not treat proposed commands as a universally validated installer. Device model, Android version, ABI, available storage, and Termux installation source can affect compatibility.

Start with:
1. Install Termux from one supported distribution source.
2. Install any Termux add-ons from that same source.
3. Update packages and confirm storage permissions.
4. Follow the issues in milestone order.
5. Record device-specific test evidence.

Official resources:
- [Termux application](https://github.com/termux/termux-app)
- [Termux packages](https://github.com/termux/termux-packages)
- [PRoot-Distro](https://github.com/termux/proot-distro)
- [Termux:X11](https://github.com/termux/termux-x11)
- [Termux:API](https://github.com/termux/termux-api)

## Scope boundaries

- No assumption of root access.
- No promise of conventional Docker/VM support.
- No assumption that Android permits reliable always-on background services.
- No claim that a phone can train large AI models locally.
- No storing private keys, tokens, or passwords in committed files.
- No use of shared storage as the default location for active Git working trees.

## Contribution and issue workflow

Issues define scope and acceptance criteria. Implementation should be submitted through focused pull requests. A feature is complete only when its documented verification steps pass and limitations are recorded.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the proposed workflow.

## Upstream code strategy

This project builds on existing Termux open-source software; it does not reimplement the terminal emulator, Android application, package manager, or Linux userland.

### Upstream repositories

- **Primary application source:** [termux/termux-app](https://github.com/termux/termux-app). This contains the Android app, terminal emulation, shared libraries, and app/plugin integration. The workstation's application fork should be based on this repository.
- **Package build infrastructure:** [termux/termux-packages](https://github.com/termux/termux-packages). This contains package build scripts and patches. Reuse it as an upstream dependency; maintain a fork only if workstation-specific package changes are necessary.
- **Optional desktop integration:** [termux/termux-x11](https://github.com/termux/termux-x11).
- **Optional Android API integration:** [termux/termux-api](https://github.com/termux/termux-api).

### Repository responsibilities

This repository is the **workstation integration and distribution project**: setup automation, configuration, curated package profiles, compatibility testing, documentation, and release evidence. The Termux application source remains in a separate fork so upstream history and synchronization are preserved.

Do not copy the entire Termux source tree into this repository or replace upstream licensing/notices. Preserve upstream copyright, license files, attribution, and commit history. Track the exact upstream repository, branch, tag, and commit used by each workstation release.

### Forking and synchronization

1. Fork `termux/termux-app` into the `od-prog` account as a separate repository.
2. Keep the upstream Termux repository as the `upstream` remote and the personal fork as `origin`.
3. Build and validate an unmodified upstream baseline before applying workstation-specific changes.
4. Keep changes in focused commits/branches and regularly compare against upstream.
5. Fork `termux/termux-packages` only when a concrete package patch or custom package requires it.
6. Do not change the Android application package ID, signing identity, bootstrap prefix, or plugin integration casually; Termux documents these as coordinated fork/build concerns.

The first fork integration issue is tracked in [issue #19](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/19).
