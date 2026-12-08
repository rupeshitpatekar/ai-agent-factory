#!/bin/sh
# Run from any directory. Project-owned checks run at the project root.
set -eu
cd "$(dirname "$0")/../.."
case "${1:-}" in
  fast|full) mode=$1 ;;
  *) echo 'Usage: sh .claude/agent-factory/check.sh fast|full' >&2; exit 2 ;;
esac
gate=".claude/agent-factory/$mode.sh"
if [ ! -f "$gate" ]; then
  echo "UNCONFIGURED: add $gate with your project's $mode check, or run the project check directly." >&2
  exit 3
fi
exec sh "$gate"
