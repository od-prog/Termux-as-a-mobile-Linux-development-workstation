# CZ G6 — Android In-App Local AI

**Status:** Proposed engineering design (not implementation evidence)  
**Product:** CZ  
**Application ID:** `com.termux.dev`  
**Runtime prefix:** `/data/data/com.termux.dev/files/usr`  
**Primary target:** Android ARM64  
**Inference policy:** Local-first; no hosted AI fallback  
**Roadmap:** G6 issues [#46](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/46) and [#47](https://github.com/od-prog/Termux-as-a-mobile-Linux-development-workstation/issues/47)

## 1. Executive decision

CZ G6 proposes an optional, integrated local AI subsystem in the existing CZ Android application. It will provide:

- An in-app AI chat interface and model manager.
- Downloadable, locally managed models and on-device inference.
- Optional integration with a user-controlled local Ollama server.
- A coding-agent integration with workspace-scoped file and terminal tools.
- Project-aware persistent memory.
- Explicit approval for sensitive operations.
- Offline inference after model acquisition.

CZ remains usable when AI is disabled or unavailable. AI is not a prerequisite for terminal, package management, editing, Git, or builds.

**Primary technical direction:** existing Java/AndroidX/XML UI; `llama.cpp` through an Android NDK-built JNI library for on-device inference; a provider-neutral interface; OpenCode as the first agent compatibility candidate; SQLite plus project-local Markdown for memory; model storage outside the Termux package prefix; and existing Termux process/session conventions for command execution.

Ollama is an optional local model server on a separate computer. It is not a required Android runtime.

## 2. Repository boundaries

- **Application repository — [od-prog/termux-app](https://github.com/od-prog/termux-app):** Android screens/navigation, native inference integration, model management, AI lifecycle, agent permissions, workspace integration, Android tests, and APK packaging.
- **Workstation roadmap — this repository:** architecture decisions, provider/privacy policy, agent requirements, model compatibility policy, security acceptance criteria, and G6 milestone tracking.

The roadmap repository owns the product-level architecture. The app repository owns its implementation. Link the two repositories' issues, PRs, commits, and evidence; do not maintain competing full descriptions of the same architecture.

## 3. Architecture

```text
CZ Android application
├── CZ AI interface
│   ├── Chat / model manager / agent tasks
│   ├── Approval screen / diagnostics
├── CZ AI coordinator
│   ├── Provider registry / model manager
│   ├── Session manager / permission manager
│   └── Task persistence
├── Inference subsystem
│   ├── On-device provider: llama.cpp JNI
│   └── Trusted local-host provider: Ollama API
├── Agent subsystem
│   ├── OpenCode adapter
│   ├── Workspace filesystem tools
│   ├── Terminal command adapter / Git tools
│   └── Approval policy
└── Local data
    ├── Model files and metadata
    ├── Agent sessions and project memory
    └── Audit history
```

The interface, agent, and inference provider must be independent. Replacing llama.cpp must not require rewriting the UI or project-memory implementation.

## 4. Inference engine

### 4.1 On-device runtime

Use `llama.cpp` as the first Android inference implementation. Build for `arm64-v8a` with the Android NDK and expose inference through JNI. Initial capabilities:

- Load/unload a GGUF model.
- Configure context length.
- Submit prompts and stream generated tokens.
- Cancel generation.
- Report memory and inference state.
- Return structured errors and release native memory safely.

Start with CPU inference. Hardware acceleration is an optional optimisation, not a release prerequisite.

### 4.2 Native build integration

The existing `app/src/main/cpp/Android.mk` builds `libtermux-bootstrap` from bootstrap assembly and C sources. Do not replace or repurpose it.

1. Create a separate G6 native build pipeline.
2. Pin the llama.cpp source revision.
3. Build llama.cpp/ggml and the CZ JNI bridge with CMake and the Android NDK.
4. Link required dependencies into the CZ JNI library where practical.
5. Stage generated ABI libraries in a dedicated output directory.
6. Package those libraries through Gradle without changing the bootstrap build.
7. Verify loading on the target Android API and ABI.

ARM64 is the first inference target. Other APK ABIs must continue to build and may report AI unsupported until their native libraries exist.

### 4.3 Provider interface

A provider-neutral Java contract should expose capabilities, health, active model, load, streaming generation, cancellation, and unload. Initial implementations:

- `LlamaCppProvider`
- `OllamaProvider`

Provider selection must be explicit and visible to the user.

### 4.4 Local API bridge

If required by OpenCode, provide an optional OpenAI-compatible bridge:

- `GET /health`
- `GET /v1/models`
- `POST /v1/chat/completions`

Bind exclusively to loopback, use an ephemeral port and an unpredictable per-session authentication token. Do not bind to `0.0.0.0` or expose inference to other apps/devices without a separately reviewed security design. This is an internal adapter, not a cloud service.

## 5. Model manager

Responsibilities include catalogue, download/cancellation, resumable downloads, SHA-256 verification, metadata/licence, quantisation/context settings, compatibility checks, loading/unloading, storage monitoring, and confirmed deletion.

A model file's presence does not mean it is safe to load. Before loading, check ABI, available RAM and storage, file size, metadata, context configuration, and runtime compatibility. Admission estimates must include weights, context/KV cache, inference buffers, native runtime overhead, and Android OS reserve. Refuse unsafe loads rather than repeatedly risking OOM crashes.

Model tiers:

- **Mobile:** small quantised models for constrained devices.
- **Advanced mobile:** larger models only where measured capacity permits.
- **Developer workstation:** larger models such as Qwen3-Coder-Next; not the default Android target.

Review model licences and redistribution permissions before bundling or listing downloadable models.

## 6. Storage design

Do not store models inside `$PREFIX`. Use a separate directory under the application-specific Termux home:

```text
$HOME/.local/share/cz-ai/
├── models/
├── metadata/
├── sessions/
├── memory/
├── cache/
└── logs/
```

Derive the path from `TermuxConstants` (including existing `TERMUX_HOME_DIR` and `TERMUX_FILES_DIR`) rather than hardcoding the package path. Keep AI model data separate from APT, bootstrap, and package-management state. Removable/shared storage through Android Storage Access Framework is optional future work, not a first-release prerequisite.

## 7. Agent integration

### 7.1 OpenCode compatibility first

Roadmap issue #47 selects OpenCode as the first coding-agent candidate. Prove it works in the custom Termux environment; desktop Linux support is not evidence of Android/Termux compatibility. The spike must verify Node/runtime compatibility, ARM64 executable availability, package installation, local-provider configuration, tool execution, file access, session persistence, and process termination/recovery.

OpenCode is initially an optional Termux-side developer component, not a mandatory APK dependency. If incompatible, document the blocker and select a supported alternative. Do not silently claim support or build a replacement autonomous agent without an architecture decision.

### 7.2 Agent adapter

The CZ adapter starts/stops sessions, selects the configured local provider, supplies selected workspace context, streams agent events, receives tool requests, enforces permissions, persists state, and reports completion/failure.

### 7.3 Workspace tools

Initial tools: list/read/search/create/edit files; inspect Git status and diffs; run approved commands/tests; and read command output. All filesystem access is confined to the selected workspace. Resolve canonical paths and reject traversal and symlink escapes.

### 7.4 Terminal execution

Do not create a second unrestricted shell system. Adapt existing Termux execution/session conventions while preserving CZ identity, command runners, lifecycle, output handling, exit codes, and cancellation. The model never receives implicit root privileges.

## 8. Android application integration

Follow the existing Java, AndroidX, and XML conventions. Proposed new paths (not existing files):

```text
app/src/main/java/com/termux/app/ai/
├── CZAIActivity.java
├── CZAIController.java
├── CZAIService.java
├── AIProvider.java
├── LlamaCppProvider.java
├── OllamaProvider.java
├── ModelManager.java
├── AgentManager.java
├── WorkspaceManager.java
├── AIPermissionManager.java
└── AIMemoryManager.java

ai-native/
├── CMakeLists.txt
├── llama.cpp/
└── czai-jni/
    ├── czai_jni.cpp
    └── czai_jni.h
```

Preservation requirements:

- `TermuxActivity.java`: add CZ AI navigation without disturbing terminal lifecycle/session handling.
- `TermuxService.java`: do not load models or manage inference here. Its shell/task cleanup must not terminate an independent AI session unexpectedly.
- `TermuxConstants.java`: use package-derived paths; never hardcode the stock Termux prefix.
- `AndroidManifest.xml`: register only required internal activities/services; keep AI components non-exported unless a separately reviewed interface requires otherwise.
- `strings.xml`: add labels using existing resource conventions.
- `app/build.gradle`: retain existing `ndkBuild`; package generated inference JNI libraries through a separate path.

Do not change the Android namespace, `com.termux.dev` identity, signing identity, or custom prefix to implement G6.

## 9. Inference lifecycle

Use a dedicated AI lifecycle component separate from `TermuxService`:

1. User opens CZ AI.
2. CZ checks hardware and model availability.
3. User selects a model.
4. AI component loads the model.
5. User submits a request; tokens stream to the UI.
6. User can cancel generation.
7. Model can be unloaded to release RAM.

First release guarantees operation while CZ is actively in use. Background continuation is separately tested, not assumed. Persist task state for recovery, but do not promise unrestricted Android background execution. If a foreground service is later needed, review service type, permissions, and Android-version rules explicitly; do not misclassify arbitrary inference as `dataSync` or `mediaProcessing`.

## 10. Privacy and security

Default is on-device inference. Hosted/cloud inference, OpenRouter, hosted API fallback, automatic external-provider selection, and silent project uploads are prohibited.

A local Ollama server on another computer is a distinct, explicitly configured provider. The existing app G6 preflight documentation refuses non-loopback endpoints, while roadmap issue #46 describes reachable host/LAN Ollama. **This policy conflict remains an explicit G6.0 decision:** until resolved, the implementation must not enable LAN endpoints. If trusted-LAN Ollama is approved, require explicit trusted-host configuration, clear network disclosure, and authentication. Public internet endpoints remain unsupported.

Permission levels:

- Level 0: chat only.
- Level 1: read selected workspace.
- Level 2: create/edit workspace files.
- Level 3: execute approved commands.
- Level 4: advanced operations requiring explicit confirmation.

Always require approval for destructive file operations, package installation, Git push, release publication, deployment, access outside the selected workspace, and network operations that transmit project data. Maintain an auditable action history. Redact credentials/secrets from prompts, logs, and tool results. Treat repository content, model output, and terminal output as untrusted; none can override permission policy.

## 11. Persistent project memory

Use SQLite for structured session/project metadata and Markdown for human-readable context:

```text
$HOME/.local/share/cz-ai/memory/
├── global/
├── projects/
│   └── project-id/
│       ├── PROJECT.md
│       ├── AGENTS.md
│       ├── DECISIONS.md
│       ├── TASKS.md
│       └── KNOWN_ISSUES.md
└── index/
```

Scope memory by project. Users can inspect, edit, and delete it. Do not silently ingest every repository file; context selection must be visible and controllable. Semantic/vector retrieval is later work, not a first-release prerequisite.

## 12. G6 implementation milestones

- **G6.0 — Architecture and policy:** approve design; resolve loopback/trusted-LAN policy; record provider/agent decisions; define licensing and compatibility rules.
- **G6.1 — Native inference prototype:** pin llama.cpp; build ARM64 JNI; load a small GGUF; stream, cancel, unload safely; measure RAM and thermal behaviour.
- **G6.2 — Android integration:** add navigation, model manager, chat, status/cancel; verify AI-disabled operation.
- **G6.3 — Agent integration:** test OpenCode in custom Termux; connect local provider; implement workspace tools/approvals; complete a multi-file coding task.
- **G6.4 — Project memory:** SQLite sessions; Markdown memory; scoped retrieval; inspect/edit/delete controls.
- **G6.5 — Security/offline:** workspace isolation, secret redaction, command approvals, offline inference, no hosted fallback.
- **G6.6 — Device compatibility:** ARM64 emulator and TECNO KM5; additional RAM tiers; measure load time, token rate, memory, battery, temperature; publish matrix.
- **G6.7 — Release acceptance:** custom-prefix APK; identity/prefix checks; clean compatible emulator; AI integration/instrumentation tests; inspect complete report; prepare signed RC.

## 13. Acceptance tests

**Application integrity:** package ID `com.termux.dev`; CZ label; prefix `/data/data/com.termux.dev/files/usr`; official `com.termux` untouched; bootstrap and APT intact.

**Inference:** compatible model downloads and SHA-256 verifies; safe load; prompt response; streaming; cancellation; resource release on unload; safe insufficient-memory handling.

**Agent:** create a multi-file project, run it, diagnose an injected failure, edit source, rerun tests, and report actual command results; reject workspace escape attempts.

**Privacy:** inference works without internet after model acquisition; no hosted fallback; no unapproved data transmission; secrets redacted; provider/model visible to user.

**Lifecycle:** UI can stop inference; interruption does not corrupt project files; session state is recoverable; terminal remains operational with AI disabled.

G6 is not complete until all applicable tests pass with reproducible evidence.

## 14. CI separation from G5

G6 has its own branch, workflows, reports, and acceptance criteria. It must not use G5 PR #43 as its implementation base, alter G5 terminal/keyboard/dashboard acceptance, depend on G5 merge to start, claim G5 acceptance from G6 results, or reuse G5 reports as G6 evidence.

G6 may reuse stable build scripts and custom-prefix preparation logic, but must run its own custom-prefix APK build and AI test suite. G5 remains independently open until its own ARM64 emulator and instrumentation evidence is accepted. The app repository's G6 preflight PR #46 remains separately reviewable and is not inference implementation.

## 15. Definition of done

G6 is complete when CZ has a working optional local AI experience that runs a verified compatible Android model; provides a usable in-app interface; supports a validated local coding agent; reads/modifies approved workspaces; gates sensitive actions; maintains project memory; works offline after model acquisition; preserves CZ identity/custom prefix; passes its own emulator/device acceptance; and leaves core terminal functionality operational when AI is disabled.

**Architecture principle:** CZ owns the Android experience, local inference, and permissions. OpenCode supplies the advanced agent where compatibility is proven. Ollama is an optional local-host provider subject to the explicit endpoint policy. Models are replaceable; no cloud service is required.

## Immediate engineering sequence

Start with a separate ARM64 inference proof of concept using a small GGUF model and the existing Android NDK configuration. Verify native model loading, token streaming, cancellation, and memory release before introducing UI or an autonomous agent. Begin with a modest context size and measure memory use on the target device; larger contexts can sharply increase memory requirements.

**Evidence status:** This document is a proposed design. It does not claim repository implementation, a successful native build, model inference, OpenCode compatibility, or G6 acceptance. No G5 files, branches, issues, or acceptance records are part of this design.
