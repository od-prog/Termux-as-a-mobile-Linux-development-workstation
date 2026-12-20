# Device support matrix and platform constraints

This document defines how the workstation records device compatibility. A supported Termux installation or a passing test of one component does not establish that the complete workstation is supported.

## Support profiles

| Profile | Definition | Current status |
|---|---|---|
| Platform eligible | A rootless Android device on an Android version and CPU ABI supported by the selected Termux distribution and the packages required for the tested feature. This is an eligibility condition, not a workstation support claim. | Android 7+ is the upstream Termux app-and-package baseline stated by the Termux project. The selected repository and each package still need checking. |
| Recommended validation target | The primary device configuration used for repeatable feature testing. It becomes a supported workstation profile only after the core setup, toolchain, workspace, and relevant recovery checks pass and are recorded below. | ARM64 Android is the first validation target for this project. No complete workstation profile has passed all of those checks yet. |
| Experimental / untested | Other Android versions, ABIs, vendors, ROMs, Termux sources, or optional layers without matching end-to-end evidence. | All configurations outside a recorded test entry. Android 5/6 is not eligible for upstream Termux package updates. |

No minimum RAM or free-storage number is claimed yet. Record both values for each test and establish a threshold only after representative package installation and workload measurements.

## Current device evidence

| Device | Android | ABI | Termux source / app | Evidence scope | Workstation status |
|---|---|---|---|---|---|
| TECNO KM5 | Android 15 | ARM64 / `arm64-v8a` | Custom fork `com.termux.dev` | Successful clean-device run [50687602634](https://github.com/od-prog/termux-app/actions/runs/50687602634) recorded the TECNO KM5 identity and passed custom-prefix package installation plus a genuine Git downgrade/upgrade. Device report artifact 17391148704 has SHA-256 `ea38084dcd0efb8c654a63f603908b8931b1190b9e57cc6c0141bb113e163ea8`. This is app/package evidence only; the workstation's complete toolchain, workspace, backup, and optional service profiles remain untested. | Candidate validation device; full workstation support not established. |

Do not record a device as supported based only on APK installation, a CI build, or a package-repository test.

## Fields required for each test record

Record these fields in the issue, test report, or release evidence:

- Device manufacturer and model; omit serial numbers, IMEI, account names, and other personal identifiers.
- Android release and API level; note the ROM/vendor build when it affects behavior.
- Device-reported primary ABI and Termux package architecture. Useful commands are:
  ```sh
  getprop ro.build.version.release
  getprop ro.build.version.sdk
  getprop ro.product.cpu.abi
  dpkg --print-architecture
  ```
- Total RAM and available private-storage space at test start.
- Whether the device is rooted; rootless is the baseline.
- Termux distribution source, application ID, app version, and build variant. Any tested Termux add-ons must use the same distribution source/signing identity as the app; record that source when add-ons are tested.
- Package repository configuration and the date of the test.
- Power state and relevant vendor battery/background restrictions.
- Exact commands, exit codes, package versions, expected and observed results, and links to retained logs/artifacts.
- Which feature was tested and which acceptance criteria remain untested.

Avoid uploading logs that contain tokens, private keys, home-directory usernames, or personal file paths.

## Platform constraints and project non-goals

- **Rootless operation is the baseline.** A feature requiring root is outside the default profile and must be explicitly optional.
- **Android application storage is private by default.** Keep active repositories, executables, credentials, and configuration under Termux's private home. Shared storage is for interchange and user-accessible files; its access and filesystem behavior differ from the private Linux prefix. Do not promise normal Unix permissions, symlinks, or executable semantics there.
- **Android controls background work.** Android's background execution limits and device-vendor power management can stop or defer work when Termux is not foregrounded. Do not promise uninterrupted daemons or always-on services; test foreground, screen-off, and process-restart behavior for any feature that depends on them.
- **ABI is a package constraint.** A device ABI alone does not prove that a package is available or runnable. Confirm Termux architecture, repository availability, and native library compatibility for the tested package set.
- **PRoot is a userspace compatibility layer.** It does not provide a separate kernel, kernel modules, or conventional root privileges.
- **The project does not guarantee Docker/VM support, kernel-module support, systemd, GPU model training, or unrestricted background services.** These remain unsupported unless a narrowly scoped feature is demonstrated on a recorded device profile.

## Source references

- [Termux application README: supported Android versions, distribution sources, and add-on signing consistency](https://github.com/termux/termux-app#installation)
- [Android NDK: supported ABIs](https://developer.android.com/ndk/guides/abis)
- [Android data and file storage overview](https://developer.android.com/training/data-storage)
- [Android shared storage overview](https://developer.android.com/training/data-storage/shared)
- [Android background execution limits](https://developer.android.com/about/versions/oreo/background)

Recheck upstream references and the selected Termux distribution before changing the platform eligibility statement. Evidence is date-specific; this document does not replace per-feature test records.
