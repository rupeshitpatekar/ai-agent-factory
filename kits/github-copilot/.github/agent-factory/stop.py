"""Report the result of an opt-in fast gate without continuing the turn."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
event = json.load(sys.stdin)
active = event.get("stop_hook_active", event.get("stopHookActive"))
# Only check once when the host identifies this as the initial stop.
if active is False and (root / ".github/agent-factory/fast.sh").is_file():
    try:
        run = subprocess.run(
            ["sh", ".github/agent-factory/check.sh", "fast"], cwd=root,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15,
        )
    except subprocess.TimeoutExpired:
        print("Fast gate exceeded 15s. Run it directly for evidence.", file=sys.stderr)
    else:
        if run.returncode:
            # Stop events do not reliably carry task intent. Report evidence
            # without creating a continuation or authorizing source changes.
            print(f"Fast gate failed (exit {run.returncode}).", file=sys.stderr)

# An empty result leaves the host stop decision unchanged.
print(json.dumps({}))
