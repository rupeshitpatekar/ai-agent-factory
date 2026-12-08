---
name: verify-repair
description: Verify an implementation batch, diagnose a failing check and run a bounded repair loop.
---
Repair only when the task authorizes edits. For read-only review or diagnosis, report failed checks and evidence.

1. Read the recorded project commands. If a fast gate is configured and a POSIX shell is available, from the project root run `sh .github/agent-factory/check.sh fast`. Otherwise, or on exit 3, run the applicable project command directly in the host shell. If its command is unknown, inspect project CI or manifests. Record missing tools or configuration as unverified.
2. For a failure, retain the failing test ID or file and line, expected and actual result, and a short diagnostic. Reproduce the smallest failing check. Distinguish product defects from test or environment failures.
3. Fix the root cause within scope. Rerun the named check and fast verification. Keep each finding open until its check passes. Never weaken a check to exit the loop.
4. Stop repair when the same failure remains after two successive attempts or after five repair iterations total. Report attempts, evidence and the decision or dependency needed.
5. After a passing fast check, use its recorded result. If you own final verification, run `sh .github/agent-factory/check.sh full` or the project’s equivalent once for the accepted revision. Another gate cycle requires a new fix. If the command is denied, report incomplete verification. Report the command, exit status, observed test counts and anything skipped. Confirm the changed entry point meets the original acceptance criterion.
