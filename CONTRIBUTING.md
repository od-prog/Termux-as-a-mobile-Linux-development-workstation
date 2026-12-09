# Contributing

## Workflow

1. Select an open issue and read its dependencies and acceptance criteria.
2. Comment with the intended implementation approach before substantial work.
3. Create a focused branch, preferably `feat/<issue-number>-short-description` or `docs/<issue-number>-short-description`.
4. Keep changes scoped to the issue. Do not claim unsupported Android/Linux capabilities.
5. Include commands, test results, device model, Android version, CPU ABI, Termux source, and relevant package versions when reporting hardware-dependent behavior.
6. Open a pull request linking the issue (for example, `Closes #12`).
7. Resolve review feedback and provide evidence for every acceptance criterion before merge.

## Evidence expectations

For setup and compatibility changes, record:
- Device manufacturer/model (omit personal identifiers).
- Android version and CPU ABI.
- Termux installation source and version.
- Commands executed and exit status.
- Relevant package versions.
- Expected versus observed behavior.
- Known limitations and whether the result is reproducible.

Never include access tokens, private keys, passwords, personal files, or unredacted logs containing sensitive data.

## Technical principles

- Prefer native Termux packages unless a documented compatibility need requires PRoot.
- Do not assume root, systemd, Docker daemon, kernel modules, or unrestricted background execution.
- Keep active Git worktrees in Termux private home.
- Treat Termux add-on source/signing consistency as a security requirement.
- Keep optional desktop and Android integrations separate from the minimal terminal-first baseline.
