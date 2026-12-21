#!/bin/sh
set -eu
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
awk -f switchboard.awk counts.tsv shell.html > "$TMP/index.html"
cmp index.html "$TMP/index.html"
grep -q '59.58%' "$TMP/index.html"
grep -q '50.50%' "$TMP/index.html"
grep -q '+9.08 pp' "$TMP/index.html"
for line in '285 called BART' '211 called T5' '312 called T5' '194 called BART'; do
  grep -q "$line" "$TMP/index.html"
done
sed 's/285/286/' counts.tsv > "$TMP/bad.tsv"
if awk -f switchboard.awk "$TMP/bad.tsv" shell.html > /dev/null; then
  echo 'Bad source was accepted' >&2
  exit 1
fi
printf '%s\n' 'Passed: deterministic build, paired comparator, exact confusion counts, corrupted-input rejection.'
