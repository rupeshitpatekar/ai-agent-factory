# Token cost of the agent kits

The benchmark measures the factory instructions included in one modeled invocation per role. It counts the shared steering and the role body each time, plus compact-handoff for the lead and verify-repair for the developer. It compares the previous factory profiles with the compact profiles in this change. Counts exclude client system prompts, tool schemas, source files, live conversation history, provider caching and output. They measure instruction overhead in the reference Kiro kit, whose role bodies are used to generate the other kits.

| Scenario | UTF-8 bytes before → after | cl100k_base tokens | o200k_base tokens |
| --- | ---: | ---: | ---: |
| Same four roles (lead, developer, tester, reviewer) | 19,313 → 12,683 | 3,957 → 2,548 (−35.6%) | 3,951 → 2,542 (−35.7%) |
| Small fix (lead + developer → developer only) | 12,650 → 3,419 | 2,581 → 691 (−73.2%) | 2,577 → 692 (−73.1%) |
| Same seven roles (full feature) | 27,553 → 17,518 | 5,591 → 3,462 (−38.1%) | 5,587 → 3,455 (−38.2%) |

Run the local byte count with Python. If you have a copy of the earlier kit and `tiktoken`, add the baseline and encoding options.

```sh
python3 scripts/context_benchmark.py
python3 scripts/context_benchmark.py --baseline /path/to/old/kits/kiro/.kiro --encoding cl100k_base --encoding o200k_base
```

## Compare live cost per accepted change

Use representative tasks, including an isolated bug, a change that benefits from independent review, and a cross-module feature. For each task, start from the same revision and run fresh sessions with the same client, model, settings and acceptance checks. Compare three configurations.

1. A single assistant following the repository instructions.
2. The previous factory kit.
3. The compact factory kit.

Repeat each configuration and report the median across repetitions. Record tokens from **the parent and every child**, separating uncached input, cached input and output where available. Record elapsed time, failed attempts, acceptance checks, and material defects found before merge. Keep failed runs in the cost totals. Report total tokens divided by accepted changes and, where pricing is available, actual spend divided by accepted changes. If a client exposes no per-child usage or only partial totals, label the result accordingly.

Use the single-assistant result to judge when a squad earns its cost. An independent review can justify extra tokens when it catches a material defect or improves acceptance. For routine fixes, the compact workflow keeps verification in one session. No live usage or defect-rate data was collected for this repository benchmark.
