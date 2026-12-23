# Curated package profiles

> Target: `com.termux.dev`, ABI `arm64-v8a`, prefix `/data/data/com.termux.dev/files/usr`.

These are curated workload groupings over the current published package inventory, not claims of runtime support. Package status remains authoritative from packages.csv; all current members are experimental.

## Core development workstation

Shell, source control, text/file utilities, downloads and archive handling for a minimal native development environment.

| Package | Version | Architecture | Catalogue status |
|---|---|---|---|
| `bash` | `5.3.20` | `aarch64` | `experimental` |
| `coreutils` | `9.12` | `aarch64` | `experimental` |
| `curl` | `8.24.0` | `aarch64` | `experimental` |
| `ca-certificates` | `1:2026.12.03` | `all` | `experimental` |
| `diffutils` | `3.12-2` | `aarch64` | `experimental` |
| `findutils` | `4.11.0` | `aarch64` | `experimental` |
| `git` | `2.56.1-1` | `aarch64` | `experimental` |
| `grep` | `3.12-3` | `aarch64` | `experimental` |
| `less` | `710` | `aarch64` | `experimental` |
| `make` | `4.4.1-1` | `aarch64` | `experimental` |
| `sed` | `4.10` | `aarch64` | `experimental` |
| `tar` | `1.35-3` | `aarch64` | `experimental` |
| `xz-utils` | `5.8.5` | `aarch64` | `experimental` |
| `zstd` | `1.6.0` | `aarch64` | `experimental` |

## Native C/C++ and LLVM toolchain

Compiler, linker, build system, NDK sysroot and supporting runtime/toolchain libraries.

| Package | Version | Architecture | Catalogue status |
|---|---|---|---|
| `binutils` | `2.47` | `aarch64` | `experimental` |
| `binutils-cross` | `2.47` | `aarch64` | `experimental` |
| `clang` | `21.1.8-3` | `aarch64` | `experimental` |
| `cmake` | `4.5.1` | `aarch64` | `experimental` |
| `lld` | `21.1.8-3` | `aarch64` | `experimental` |
| `llvm` | `21.1.8-3` | `aarch64` | `experimental` |
| `llvm-tools` | `21.1.8-3` | `aarch64` | `experimental` |
| `make` | `4.4.1-1` | `aarch64` | `experimental` |
| `ndk-sysroot` | `30` | `aarch64` | `experimental` |
| `libc++` | `30` | `aarch64` | `experimental` |
| `libcompiler-rt` | `21.1.8-3` | `aarch64` | `experimental` |
| `libllvm` | `21.1.8-3` | `aarch64` | `experimental` |
| `libpolly` | `21.1.8-3` | `aarch64` | `experimental` |

## Python development

Python interpreter, packaging bootstrap assets, common runtime libraries and optional GUI/XCB integration.

| Package | Version | Architecture | Catalogue status |
|---|---|---|---|
| `python` | `3.14.10-2` | `aarch64` | `experimental` |
| `python-ensurepip-wheels` | `3.14.10-2` | `all` | `experimental` |
| `python-tkinter` | `9.1.0-1` | `aarch64` | `experimental` |
| `python-xcbgen` | `1.17.0-4` | `all` | `experimental` |
| `sqlite` | `3.55.0` | `aarch64` | `experimental` |
| `libsqlite` | `3.55.0` | `aarch64` | `experimental` |
| `libffi` | `3.8.3` | `aarch64` | `experimental` |
| `openssl` | `1:3.6.5` | `aarch64` | `experimental` |
| `ca-certificates` | `1:2026.12.03` | `all` | `experimental` |
| `curl` | `8.24.0` | `aarch64` | `experimental` |
| `gdbm` | `1.26-1` | `aarch64` | `experimental` |
| `readline` | `8.3.6` | `aarch64` | `experimental` |
| `ncurses` | `6.6.20260307+really6.5.20250830` | `aarch64` | `experimental` |

## Version control and source workflows

Git front ends and SVN interoperability with the supporting APR/Serf libraries.

| Package | Version | Architecture | Catalogue status |
|---|---|---|---|
| `git` | `2.56.1-1` | `aarch64` | `experimental` |
| `git-gitk` | `2.56.1-1` | `all` | `experimental` |
| `git-gui` | `2.56.1-1` | `all` | `experimental` |
| `git-svn` | `2.56.1-1` | `all` | `experimental` |
| `subversion` | `1.15.0-1` | `aarch64` | `experimental` |
| `subversion-perl` | `1.15.0-1` | `aarch64` | `experimental` |
| `serf` | `1.3.10-2` | `aarch64` | `experimental` |
| `apr` | `1.7.6-2` | `aarch64` | `experimental` |
| `apr-util` | `1.6.6` | `aarch64` | `experimental` |

## Status semantics

Profile membership is a curated selection, not a support promotion. Installability and support claims are governed by [the package support policy](../docs/package-support-policy.md). Consult [the full catalogue](packages.csv) for exact dependencies and archive hashes.
