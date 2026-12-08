#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
support=.claude/agent-factory/
failed=0
topic_bytes=0
for file in "$1" "${support}project-context.md" "${support}"topics/*.md; do
  [ -f "$file" ] || continue
  bytes=$(wc -c < "$file")
  case "$file" in
    "${support}"topics/*) limit=3072; topic_bytes=$((topic_bytes + bytes)) ;;
    "${support}project-context.md") limit=3072 ;;
    *) limit=4096 ;;
  esac
  if [ "$bytes" -gt "$limit" ]; then
    echo "Context budget exceeded in $file ($bytes / $limit bytes). Compact stale entries and keep evidence pointers." >&2
    failed=1
  fi
done
if [ "$topic_bytes" -gt 12288 ]; then
  echo "Combined topic budget exceeded ($topic_bytes / 12288 bytes). Deduplicate and archive detail." >&2
  failed=1
fi
exit "$failed"
