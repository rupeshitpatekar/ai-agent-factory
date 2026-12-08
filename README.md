# AI Agent Factory

**An agentic AI squad you can drop into any repository.**

Works with GitHub Copilot, Kiro, Claude Code, and Codex. Copy the kit into a new or existing project, restart your assistant, and start with your next task.

- **Agentic AI.** Work with one specialist for a quick task or let squad-lead coordinate design, implementation, testing, and review.
- **Loop engineering.** Give final verification a clear owner, capture the result, and stop when checks pass or the retry limit is reached.
- **Steerability and shared memory.** Guide agents with repo rules, role instructions, and reusable skills. Keep project conventions and lessons available across sessions.
- **Hooks.** Surface check failures and oversized context as part of the assistant’s normal workflow.
- **Self-healing.** On tasks that authorize edits, agents diagnose failed checks, fix the cause, and rerun verification. Read-only reviews report failures without making repairs.

## Quick start

1. Copy the entries for your assistant into the **root of your project**. On Windows, use File Explorer. If files overlap, merge the instructions and settings so existing project configuration is preserved.
2. Restart the assistant or open a new chat at the project root. Select `squad-lead` or ask for it by name.
3. Give it a task, such as “Use squad-lead to add password reset with tests.”

| Assistant | Copy into the project root | Project context folder |
| --- | --- | --- |
| GitHub Copilot | [`.github`](kits/github-copilot/.github) | `.github/agent-factory/` |
| Kiro | [`.kiro`](kits/kiro/.kiro) | `.kiro/agent-factory/` |
| Claude Code | [`.claude`](kits/claude-code/.claude) | `.claude/agent-factory/` |
| Codex | [`AGENTS.md`, `.codex`, and `.agents`](kits/codex) | `.codex/agent-factory/` |

**No installer or setup command.** On the first task, squad-lead reads the relevant docs, manifests, and CI configuration, saves `project-context.md`, and continues with your request. Say “Initialize this project’s context” for onboarding only. In an empty repo, it records the goal and adds commands as the project takes shape.

## How to Run It

- **End-to-end feature or bug fix.** Give `squad-lead` the goal. It selects the stages the task needs. A full feature can go from `business-analyst` and `architect` through `developer`, then `tester` and `code-reviewer` in parallel where supported. It brings in security, UX, DevOps, or documentation specialists when the change calls for them.
- **Quick task.** Stay in the current session or select one specialist. Ask `code-reviewer` to audit a change or `tester` to write unit tests.
- **Shared memory.** Specialists return findings and lessons. The lead keeps context and topic notes current, and solo specialists can update relevant notes when their permissions allow. Commit durable updates with the PR so teammates can reuse them. Project context is capped at 3 KiB and topic notes at 12 KiB combined.

## Verification and optional hooks

When the squad assigns a tester, that tester owns the full verification gate. Otherwise the developer or implementing session owns it. A failed check during a read-only task is reported as evidence. Repair runs only when the task authorizes edits. Bundled hooks report check results or memory limits and leave the turn’s stop decision unchanged.

The squad can run your existing checks directly. To configure the bundled gates, add `fast.sh` for a short check and `full.sh` for the CI-equivalent check in the project context folder. Hooks depend on client support and permissions. Bundled shell helpers require a POSIX shell. The Copilot, Claude Code, and Codex stop hooks also use Python. On Windows, use Git Bash for manual shell checks or run the project’s commands directly in PowerShell.

## Issues and contributions

[Open an issue](https://github.com/rupeshitpatekar/ai-agent-factory/issues/new) with your assistant version, kit, reproduction steps, expected behavior, and sanitized output.

To contribute, fork the repository, edit the shared profiles and skills in the [Kiro kit](kits/kiro/.kiro) or the client mappings in the [renderer](scripts/render.py), then regenerate and check the kits with Python 3.11+.

```sh
python3 scripts/render.py
python3 scripts/smoke.py
```

Include the regenerated kits and verification results in your [pull request](https://github.com/rupeshitpatekar/ai-agent-factory/pulls). Contributions use the [Apache 2.0 license](LICENSE).
