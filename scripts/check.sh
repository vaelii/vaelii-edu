#!/bin/sh
# Runs the three checks of the text: check-prose.py, check-docs.py and check-examples.py.
# Exits 1 when one of them fails, and 2 when checkouts/vaelii is missing.
cd "$(dirname "$0")/.." || exit 2
if [ ! -d checkouts/vaelii/src ]; then
  echo "check.sh: checkouts/vaelii is missing; link an engine checkout there (README.md)" >&2
  exit 2
fi
failed=
for script in check-prose.py check-docs.py check-examples.py; do
  echo "== $script"
  python3 "scripts/$script" || failed="$failed $script"
  echo
done
if [ -n "$failed" ]; then
  echo "check.sh: failed:$failed"
  exit 1
fi
echo "check.sh: all three checks pass"
