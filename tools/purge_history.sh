#!/bin/sh
# Measure, and with --go remove, the old file versions the history still holds.
#
#   sh tools/purge_history.sh        # measure only, changes nothing
#   sh tools/purge_history.sh --go   # rewrite the LOCAL history without them
#
# "Old versions" = every blob under assets/ that the history holds and that the
# current main does not use: the earlier bytes of replaced files (and of the
# veil backdrops taken out of the rotation). The current files are kept
# byte for byte, so their addresses keep serving the same thing.
#
# --go only rewrites this clone (git filter-repo). Nothing leaves the machine:
# check the result (tools/audit_urls.py --deep after the push, sizes, log),
# then push by hand:  git push --force origin main
# Every other clone must then be cloned again. See README, "Keeping the
# repository small".
set -eu
cd "$(dirname "$0")/.."

if [ -n "$(git status --porcelain)" ]; then
  echo "working tree not clean: commit or set aside first" >&2
  exit 1
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Blobs of the current main under assets/.
git ls-tree -r main -- assets | awk '{print $3}' | sort -u > "$TMP/keep"
# Every blob the history ever held under assets/.
git rev-list --objects --all -- assets \
  | awk 'NF == 2 && $2 ~ /^assets\// {print $1}' | sort -u > "$TMP/all"
comm -23 "$TMP/all" "$TMP/keep" > "$TMP/drop"

COUNT=$(wc -l < "$TMP/drop" | tr -d ' ')
BYTES=$(git cat-file --batch-check='%(objectsize)' < "$TMP/drop" | awk '{s += $1} END {print s + 0}')
echo "old versions in the history: $COUNT files, $((BYTES / 1048576)) MB before compression"
echo "repository now: $(git count-objects -vH | awk '/size-pack/ {print $2, $3}') packed"

if [ "${1:-}" != "--go" ]; then
  exit 0
fi
if ! git filter-repo --version > /dev/null 2>&1; then
  echo "git filter-repo is missing: brew install git-filter-repo" >&2
  exit 1
fi
if [ "$COUNT" = 0 ]; then
  echo "nothing to remove"
  exit 0
fi
git filter-repo --force --strip-blobs-with-ids "$TMP/drop"
git reflog expire --expire=now --all
git gc --prune=now --aggressive
echo "history rewritten locally: $(git count-objects -vH | awk '/size-pack/ {print $2, $3}') packed"
echo "check, then: git push --force origin main   (filter-repo removes the 'origin' remote: add it back first)"
