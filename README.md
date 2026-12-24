# ADEP — Agentic Development Execution Protocol

**Leader-driven software development, with evidence-based quality gates and resumable handoffs.**

[简体中文](README.zh-CN.md) · [Installation guide (中文)](docs/installation.zh-CN.md) · [Workflow](docs/workflow.md) · [Design discipline](docs/decision.zh-CN.md) · [Architecture](docs/architecture.md)

![Release](https://img.shields.io/badge/release-v1.9.0--beta.3-orange) ![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

ADEP is a development protocol for AI coding agents. The current implementation integrates **Claude Code and Git** using a global instruction file, lifecycle hooks, a project-local task state, and a native Git pre-push hook. It is not an official Anthropic or OpenAI product.

The project starts from a simple premise: writing code is not the same as delivering verified software. A Leader agent manages requirements, design, delegation, integration, review and delivery; implementation agents carry out bounded tasks when the environment supports them.

## v1.9.0-beta.3

Language-neutral complexity review. The optional quality command interprets supplied metrics without enforcing size limits. See the [guide](docs/quality.zh-CN.md).

## v1.9.0-beta.2

Bounded startup, paginated tasks, module-aware search, verified history and canonical checkpoint paths. See [memory guide](docs/memory.zh-CN.md).

## v1.9.0-beta.1

Use `[ADEP:SESSION:LITE]` or `[ADEP:SESSION:OFF]` for the current session and worktree. Reset with `[ADEP:FULL]`. Use `[ADEP:ASK]` for questions or `[ADEP:REPORT]` for progress. The Leader claims the worktree with `state claim --session ID` and passes the same ID for subsequent writes. After reassignment include the current attempt string. Delivery checks cover staged and working changes.

Global installation overwrites managed files and removes matching legacy installation backups on success. Review `python install.py backups --preview` first. Use `--keep-claude` for a custom global entry and merge the new protocol manually. Run `python install.py doctor PATH` against an initialized project.

## 历史 v1.8.0-beta.4

FULL remains the default. Prefix the task with `[ADEP:LITE]` for targeted verification or `[ADEP:OFF]` to skip ADEP development orchestration. Repeat the prefix or use `[ADEP:CONTINUE]` for a follow-up in the same session and worktree. An ordinary new prompt restores FULL. All modes preserve push checks, project constraints and authorization boundaries. See [mode details](docs/modes.zh-CN.md). The full workflow below describes FULL mode.


## v1.8.0-beta.3

Resume an existing worktree with a local checkpoint, incremental notes and a short task summary. Verify prior writers before reassigning work. Snapshot stamping preserves LF, CRLF and UTF-8 BOM. See [recovery and upgrade guidance](docs/resume.zh-CN.md).

## v1.8.0-beta.2

The full protocol remains the default. Every specialist now has a concrete counterexample to check. The installer offers an optional indexed entry point with `python install.py global --compact`. The complete protocol stays in the installed distribution. Run the usual global install to restore the full entry point. Use `--keep-claude` instead to retain your current entry and merge manually.

The CLI separates evidence submission from acceptance, checks completion before writing S9 and lets the Leader reopen the same task without losing its task list. Review [upgrade notes](docs/installation.zh-CN.md), [behavioral examples](docs/scenarios.zh-CN.md) and the [test record](TEST-RESULTS.md) before upgrading.

## Features

- **Core-flow architecture governance:** identify and persist multiple core workflows; implement independent optional extensions as configurable plugins, and required replaceable capabilities through stable contracts. Verify enabled/disabled paths and core invariants.

- **R0–R7 reasoning and decision discipline:** problem framing, evidence, root cause, alternatives, counterexamples and independent pre-implementation critique; also applies to substantial read-only technical questions.
- **Design gate:** newly classified L2/L3 Git tasks must register structured design evidence before advancing to S4–S9; legacy active states remain compatible.
- **Worktree policy:** default isolation for L2, mandatory isolation for L3 where available, separate write workspaces for parallel implementers.
- **S0–S9 workflow:** context loading, requirements, investigation, design, planning, documentation/tests, implementation, runtime verification, review and delivery.
- **G0–G9 and D1–D4 gates:** explicit workflow and team acceptance rules, including mandatory delegation of suitable L3 work when subagents are available.
- **One-time global installation:** the Leader initializes each project under its granted permissions; no per-project setup is expected from the user during routine use.
- **Zero-cost handoff as a goal:** `.adep/TODO.md`, `.adep/HANDOFF.md`, and optional `.adep/TODO-FIN.md` retain task progress and next steps across sessions.
- **Two-layer push protection:** Claude Code preflight plus native Git validation of the actual references being pushed. A SHA-256 fingerprint binds the staged tracked tree, including TODO, to HANDOFF (excluding HANDOFF itself).
- **Local lifecycle checks:** nine Claude Code hook events, task evidence checks, and separate local state for each worktree.
- **No third-party Python dependencies.**

## Quick start

Requirements: Python 3.10+, Git, Claude Code with the configured hooks supported (recommended v2.1.295+); Windows additionally needs Git for Windows / Git Bash.

Clone or download this repository, open a terminal in its root, and run:

```bash
python install.py global
```

Use `python3` instead if needed. The installer backs up existing global `CLAUDE.md` and `settings.json`, installs ADEP rules, merges the nine hook events, and deploys the project initializer and templates under the Claude configuration directory. It preserves unrelated hooks and settings. **The global instruction file is replaced by default.** To retain your own instruction file and merge ADEP rules yourself, use `python install.py global --keep-claude`.

Restart Claude Code, run `/hooks`, and verify the events are registered. Then open a disposable Git project and give Claude a development task. The Leader should check the project in S0 and initialize missing project files itself. Read-only conversations do not initialize a project. Conflicts with existing Git hooks or insufficient permissions must be resolved, not bypassed.

The shipped protocol uses Simplified Chinese for collaboration, comments and logs and defaults to the name Devin. These are user-configurable conventions; the implementation's document headings are currently Chinese. The English README does not imply an English-language protocol implementation.

## Previous v1.6 upgrade — Full specialist team

One global install deploys 54 specialist subagents (30 enhanced existing roles plus 24 new ones). Each has domain-specific inputs, decisions, boundaries, acceptance evidence and handoff partners. The Leader routes by actual scope and risk, including an explicit UI/UX design-to-visual-QA lifecycle. See [complete team responsibilities and scenarios](docs/team.zh-CN.md). No external design/browser service or credentials are bundled. Existing hooks, state format and push checks are unchanged.

## Previous v1.5 role governance

One global install also registers 30 user-scoped specialist subagents, with explicit Leader/worker scope, role-specific tool allowlists, worktree defaults for writers, and safe fallback. Run `/agents` after restart. See the [role catalogue](docs/agents.zh-CN.md). Existing unrelated agents are preserved; a conflicting unmanaged name blocks installation. Bash-capable agents are not a security sandbox.

## Previous v1.4 architecture upgrade

Run the same global installation command and restart Claude Code. v1.4 adds architecture governance (§4.1) and [guidance](docs/core-flows.zh-CN.md) while retaining all v1.3 rules and executable logic. The new architecture requirements are enforced by the Leader protocol, not a new semantic hook. Configuration-based switching may require restart; live hot-plug is not mandatory. Existing projects retain their state.

From v1.3: This release adds evidence-driven technical decisions, a Critic Agent role and a structured design gate. It retains v1.2 behavior that distinguishes malformed hook input from damaged project state, accepts UTF-8 BOM, reports advisory PostToolUse failures without claiming successful validation, and provides a locked, atomic state CLI with explicit backup recovery and repair. Existing push checks remain unchanged. See the [installation guide](docs/installation.zh-CN.md).

## How it works

```mermaid
flowchart TD
    U[User request] --> L[Leader: S0–S3 context, analysis and design]
    L --> X[R0–R7 evidence, alternatives and critique]
    X --> C{Design gate passed and key decision required?}
    C -->|Not passed| X
    C -->|Passed, confirmation needed| Y[User confirmation]
    C -->|Passed, no confirmation needed| P[S4 plan and delegate]
    Y --> P
    P --> T[S5 docs and failing tests]
    T --> I[S6 implementation]
    I --> V[S7 integration and runtime verification]
    V --> R[S8 independent review]
    R --> G{Gates passed?}
    G -->|No| L
    G -->|Yes| H[S9 handoff and delivery]
    H --> A{Push authorized?}
    A -->|Yes| B[Commit fresh handoff and snapshot]
    B --> N[Claude preflight + Git pre-push]
    A -->|No| D[Local delivery]
    N --> D
```

ADEP does not create agents by itself. The instruction protocol tells the Leader to use the host's actual agent tools and to verify results. Lifecycle hooks check the recorded task state, not whether every claim in a report is true.

## Hooks

| Event | Purpose |
| --- | --- |
| `UserPromptSubmit` | Select a per-request workflow without modifying project state |
| `SessionStart` | Recover context and remind the Leader to initialize a project |
| `PreToolUse` | Preflight recognized Git push commands |
| `PreCompact` | Check handoff structure and preserve recovery guidance |
| `TaskCompleted` | Check recorded task evidence |
| `SubagentStop` | Check registered agents' results |
| `Stop` | Check final delivery and applicable design record; allow genuine blocking/confirmation stops |
| `PostToolUse` | Warn about identifiable edit/diff, stage and missing design records |
| `TeammateIdle` | Check registered team members' task status |
| Git `pre-push` | Check the actual pushed commit snapshots and handoff updates |

The Leader should update both handoff documents before every push, stage the relevant code and TODO, run `adep.py stamp`, stage HANDOFF, commit, and then push only if authorized. See the [detailed guide](docs/installation.zh-CN.md) for exact commands, templates, worktrees and configuration recovery.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests use isolated temporary Git repositories and simulated Claude Code event payloads. The [test record](TEST-RESULTS.md) documents the original Linux run and release checks. GitHub Actions is configured for Linux, macOS and Windows with Python 3.10 and 3.13; results from actual hosted runners will be available after publication.

## Current status and limitations

**Public beta, not a production security boundary.**

- The design CLI and Stop check structure, not the truth of facts or the quality of reasoning. They gate registered L2/L3 tasks, not all tool writes. Legacy active records without a level are retained for migration. Independent critique, worktree policy and read-only analysis are instruction-level obligations. The hooks do not enforce every S0–S9 transition or independently verify agent calls.
- Native Git hooks can be bypassed by a user with local configuration or execution access. Enforce mandatory remote policy on the server if required; branch protection/CI controls merging, not every push.
- The default native gate accepts branch pushes; tags, branch deletion and mirror pushes require separate governance. Complex shell or indirect commands are not fully recognized by preflight.
- Real Claude Code end-to-end tests, Windows/macOS client integration and compatibility with other workflow plugins have not yet been verified. Test in a disposable project first.
- SessionStart exposes limited handoff excerpts to the model. Do not store secrets or unnecessary personal data in those documents.
- Configuration rollback is documented in the [installation guide](docs/installation.zh-CN.md#6-卸载或回滚); there is no standalone automated uninstall command in this release.

## Project files

| File | Description |
| --- | --- |
| `CLAUDE.md` | Complete development protocol, in Simplified Chinese |
| `settings.json` | Global Claude Code hook configuration |
| `install.py` | Global installation and repository initialization/checks |
| `hooks/adep.py` | Shared gate implementation |
| `templates/` | Project handoff and local state templates |
| `tests/` | Integration and regression tests |
| `docs/` | Architecture, workflow and usage guides |

For maintainers: [Publishing guide (中文)](docs/publishing.zh-CN.md).

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CHANGELOG.md](CHANGELOG.md).

## License and credits

MIT — see [LICENSE](LICENSE). ADEP was developed from the project originator's engineering rules with AI-assisted design and implementation. Claude Code and Git are independent upstream tools; no endorsement is implied.


## Production engineering / 生产级工程治理

P0–P9 专项检查与 54 个角色职责增强：[生产级工程治理](docs/production.zh-CN.md)。P 项由角色按证据判断。beta.2 另加强了任务、交接与 Git 结构检查。
