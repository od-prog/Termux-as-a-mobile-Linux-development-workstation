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

See [docs/roadmap.md](docs/roadmap.md) for issue sequencing and phase exit criteria.

## Getting started

The project is currently in planning. Do not treat proposed commands as a universally validated installer yet. Device model, Android version, ABI, available storage, and Termux installation source can affect compatibility.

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
