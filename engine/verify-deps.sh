#!/usr/bin/env bash
set -eu
check(){
  test "$(git -C "$1" rev-parse HEAD)" = "$2" && test -z "$(git -C "$1" status --porcelain)" ||
    { echo "Revision mismatch or dirty dependency: $1" >&2; exit 1; }
}
if [ -n "${FLOW_DEP_ARCHIVES:-}" ]; then
  python3 engine/verify-archives.py "$FLOW_DEP_ARCHIVES/wamr.tgz" "$WAMR" "$FLOW_DEP_ARCHIVES/oboe.tgz" "$OBOE"
else
  check "$WAMR" b124f70345d712bead5c0c2393acb2dc583511de
  check "$OBOE" b15f5e39c01a7ada306d959e5129620b145fb8b4
fi
