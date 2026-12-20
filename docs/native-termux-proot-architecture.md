# Native Termux and PRoot-Distro boundaries

This architecture keeps native Termux as the workstation's normal environment. Debian under PRoot-Distro is an optional compatibility layer for software that specifically needs a conventional glibc-based Linux userland. The device eligibility and evidence rules are in [the support matrix](device-support-matrix.md).

## Component map

```mermaid
flowchart TB
  A[Android device and shared Linux kernel]
  T[Termux app: native shell, packages, HOME and PREFIX]
  S[Android shared storage: file exchange]
  P[Optional PRoot-Distro guest userland]
  R[Optional authenticated remote build or development host]
  A --> T
  A --> S
  T --> P
  T -. opt-in remote workflow .-> R
```

| Layer | Responsibility | Data and execution boundary |
|---|---|---|
| Android host | Supplies the kernel, app sandbox, permissions, storage providers, network, and power/process policy. | No root or kernel changes are assumed. Android and vendor power policies remain in effect. |
| Native Termux | Default shell, package manager, editors, Git, language runtimes, compilers, and Android-facing CLI tools when available from the selected Termux repositories. | Install packages in the active Termux prefix. Keep source trees and executables under private `$HOME` or `$PREFIX`. |
| Shared Android storage | Interchange with other Android apps and users, such as exported documents or media. | Not a normal Linux workspace. Do not put active Git worktrees, executable scripts, build trees, secrets, or symlink-dependent project files here. |
| PRoot-Distro guest | Optional Debian or other Linux userland for specific glibc/Linux distribution compatibility needs. | Shares the Android kernel and device resources. Its apparent root identity is emulated; it is not Android root and does not create a VM. |
| Remote host | Optional authenticated compute or development environment for workloads that exceed on-device compatibility or resource limits. | A separate machine and trust boundary. Use SSH/Git-based access and explicit credential handling. It is not required for the baseline. |

## Native-versus-PRoot decision

| Need | Default placement | Use the other layer when |
|---|---|---|
| Shell, Git, editors, SSH, curl, jq, language runtimes, and Android integrations | Native Termux | A specific required package is unavailable or incompatible in the selected Termux repository. |
| Build tools and project dependencies | Native Termux first | The project requires a glibc-only binary or a distribution-specific build/test environment that works under PRoot. |
| Debian package compatibility | PRoot-Distro Debian, optional | Native Termux has a suitable package and the Debian layer adds no required compatibility. |
| Android APIs, Termux:API, storage permissions, device integrations | Native Termux | Keep Android-facing commands outside the guest; invoke them from the host shell where needed. |
| Kernel features, kernel modules, systemd, hardware acceleration, or privileged mounts | Not provided by PRoot | Use a supported Android API, a remote Linux host, or mark the capability unsupported. PRoot does not add kernel or Android privileges. |
| Large builds or workloads with unsuitable on-device time, memory, heat, or battery cost | Optional remote host | Run locally only after measuring the workload on a recorded device profile. |

Before adding software to Debian, record the exact compatibility need, why the native package is insufficient, the guest distribution/version, the host device profile, and a smoke test. Avoid maintaining duplicate toolchains without a demonstrated need.

## Filesystem, process, and networking behavior

- **Private Termux files:** The private app data filesystem is the supported place for active source trees and executables. The app's home and prefix paths depend on the installed application identity and Android user; scripts must use `$HOME` and `$PREFIX`, not a hard-coded `/data/data/com.termux/…` path.
- **Shared storage:** Termux exposes shared storage through links created by `termux-setup-storage`. Android's shared-storage layer does not provide all Linux filesystem behavior; in particular, symlinks and executable/project build semantics cannot be assumed. Use it for exchange, not as the default repository or build location.
- **PRoot filesystem view:** PRoot intercepts and rewrites selected filesystem-related system calls in userspace. It presents a chroot-like guest view but the processes still use the Android device's kernel, scheduler, memory, network stack, and hardware.
- **Processes and services:** Android may stop or defer background work. PRoot does not provide systemd or exempt processes from Android lifecycle and vendor power management. Service startup, shutdown, restart, and screen-off behavior need feature-specific device tests.
- **Networking:** Guest processes use the device's network environment; PRoot is not a network namespace or VPN. Android connectivity changes, DNS, captive portals, and app network restrictions can affect both host and guest.
- **Resource sharing:** Native Termux and PRoot share device CPU, memory, storage, thermal limits, and battery. A guest is not a resource-isolated container.

## Safe defaults

1. Install Termux and add-ons from one supported distribution/signing family; see the [upstream installation guidance](https://github.com/termux/termux-app#installation).
2. Keep active repositories, scripts, credentials, and build output in private Termux home. Keep secrets out of shared storage and guest bind mounts.
3. Use native packages by default. Add PRoot only for a recorded compatibility requirement.
4. Treat PRoot's simulated root as a package-manager convenience inside the guest only; never use it to justify host-level privilege assumptions.
5. Label desktop, service, remote, and PRoot features optional until tested on a documented device as described in the [device support matrix](device-support-matrix.md).

## References

- [Termux execution environment and filesystem behavior](https://github.com/termux/termux-packages/wiki/Termux-execution-environment)
- [Termux filesystem layout](https://github.com/termux/termux-packages/wiki/Termux-file-system-layout)
- [PRoot-Distro README](https://github.com/termux/proot-distro)
- [PRoot manual](https://github.com/termux/proot/blob/master/doc/proot/manual.txt)
- [Android background execution limits](https://developer.android.com/about/versions/oreo/background)
- [Android shared storage](https://developer.android.com/training/data-storage/shared)
