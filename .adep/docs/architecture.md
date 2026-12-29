# Architecture / 架构

ADEP 当前是 Claude Code + Git 的本地治理工具，不是独立 Agent 运行时。

```mermaid
flowchart TD
    R[Global CLAUDE.md] --> L[Leader / Claude Code]
    L --> A[Host agent tools]
    L --> I[Global installer and repo initializer]
    I --> P[Project TODO and HANDOFF]
    I --> S[Worktree local state]
    L --> C[Claude lifecycle hooks]
    C --> E[Shared adep.py validator]
    P --> E
    S --> E
    G[Native Git pre-push] --> E
    E --> T[Actual Git commit trees]
```

| Layer | Source | Boundary |
| --- | --- | --- |
| Protocol | `CLAUDE.md` | Defines Leader and team duties; host agent follows it |
| Installer | `install.py` | Global configuration, project template and native hook initialization; no push authorization |
| Lifecycle | `settings.json`, `hooks/adep.py` | Checks recorded tasks and recognized events, not all possible tool operations |
| Local state | `.adep/state.json` | Per-worktree coordination; not a tamper-proof authority |
| Handoff | `.adep/TODO.md`, `.adep/HANDOFF.md` | Tracked project continuity; validation of structure is not validation of truth |
| Native gate | Git `pre-push` | Checks actual ref/commit data and snapshot; does not replace server security |

## Snapshot

The `stamp` command uses `git write-tree` and hashes the sorted NUL-delimited recursive tree entries, excluding root `.adep/HANDOFF.md` itself. TODO is included, and the hash is written into HANDOFF. The pre-push validator reads the actual commit tree and requires the matching fingerprint and relevant handoff updates. This binds tracked content, not untracked files, runtime behavior, or the truth of narrative evidence.

## Initialization and isolation

Global installation copies the rules, settings, shared implementation, installer and templates to the Claude configuration directory. SessionStart only reminds the Leader to check/initialize the actual repository. The initializer preserves existing documents and third-party hooks, and excludes local state using Git's local exclude configuration. Worktrees share the native hook but maintain independent state. Conflicts must be resolved explicitly.

For installation, lifecycle details, failure behavior and rollback, see [the complete guide](installation.zh-CN.md). For normative requirements, refer to [CLAUDE.md](../../CLAUDE.md).

## v1.2 state and diagnostics

State changes use a CLI with per-worktree process locks, patch merging and atomic replacement. Worktree locks stay in Git metadata. New recovery copies, history and the search index live in the ignored `.adep/runtime/` directory. Earlier Git-local recovery files remain untouched. The Leader remains the single owner of workflow state; this is not an independent authorization or transition engine. Hook stdin is decoded strictly as UTF-8 (BOM accepted); PostToolUse reports technical failures as advisory context, while strict gates retain fail-closed behavior. Metadata-only diagnostic logs are local to the global Claude configuration.

## v1.3 reasoning and design gate

R0–R7 is an instruction-level discipline for both substantial technical discussions and S1–S3. The Leader records verified design evidence in handoff documents and uses `state design` to register structured evidence. `state update` checks new classified L2/L3 records before active/completed S4–S9 updates; `Stop` checks final delivery, and PostToolUse remains advisory. Rollback to earlier design phases, level changes and explicit recovery invalidate stale records. Legacy active states without a level remain compatible; new tasks must register level. The CLI does not authenticate claims, agent identity, or prove design correctness. Worktree isolation is a Leader policy, not a new tool sandbox. See [design guide](decision.zh-CN.md).

## v1.4 core-flow governance

The protocol adds mandatory architecture classification and persistent project documentation. Optional extensions must be configuration-switchable; required capabilities may be replaceable but not disableable. The Leader records evidence through the existing design schema and reviews implementation and actual behavior. No new semantic hook is introduced. See [core flows guide](core-flows.zh-CN.md).

## v1.5 role governance

The main session retains Leader authority. User-scoped specialist definitions under `agents/` provide read-only research/critique, bounded implementation, and isolated verification. The global installer deploys and checks these native definitions without modifying lifecycle hooks or Git push validation. Read-only roles have no shell, while execution roles rely on workspace and host permissions in addition to their task contract. See [role catalogue and routing](agents.zh-CN.md).

## v1.6 full-team governance

The 54-role catalogue adds domain-level responsibility contracts and coverage routing without changing the executable gates. UI work has design, implementation and independent visual-verification responsibilities. See [team catalogue](team.zh-CN.md).

## v1.8.0-beta.2

The optional compact entry points to the full installed protocol with a generated section index. The default entry stays complete. The local CLI checks evidence before accepting a task or persisting completion. Reopening the same task preserves its work list while invalidating delivery claims. Local state, temporary files and runtime directories are checked against the index and the evaluated tree. This does not scan every ancestor commit. See the [upgrade guide](installation.zh-CN.md).
