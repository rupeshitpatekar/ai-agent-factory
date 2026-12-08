---
name: compact-handoff
description: Pass or resume a task using paths, evidence and bounded project memory.
---
Keep one active packet at `.claude/agent-factory/tasks/<slug>/context.md` (4 KiB). Replace status and record goal, criteria, changed paths, check result and open IDs. Keep detailed findings in findings.md and pass only relevant IDs. Put raw output outside memory and link to evidence. Retrieve only the sections needed for the task.

Return `HANDOFF`, `BLOCKERS` and `LESSON` in three short lines. The lead or solo agent updates memory. Reuse a test or source pointer rather than duplicating it. Keep project-context.md within 3 KiB, each topic within 3 KiB and all topics within 12 KiB. Before saving, replace outdated notes, merge duplicates and demote detailed history to files read on request. Keep active blockers and verified rules. Shared memory excludes transcripts, secrets and customer data.
