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
# Marginal totals and net accuracy alone cannot identify the archived 2x2 matrix.
printf 'label\tBART\tT5\nBART\t286\t210\nT5\t195\t311\n' > "$TMP/preserved-totals.tsv"
if awk -f switchboard.awk "$TMP/preserved-totals.tsv" shell.html > /dev/null; then
  echo 'Changed matrix with identical headline totals was accepted' >&2; exit 1
fi
for pair in '<dt>Router fixes</dt><dd>285</dd>' '<dt>Router breaks</dt><dd>194</dd>' '<dt>Both right</dt><dd>312</dd>' '<dt>Both wrong</dt><dd>211</dd>' 'Net: 285 − 194 = <strong>+91</strong>'; do
  grep -Fq "$pair" "$TMP/index.html"
done
printf '%s\n' 'Passed: deterministic build, paired comparator, exact confusion counts, corrupted-input rejection.'
# Failed input must not emit a partial or misleading report.
: > "$TMP/empty.html"
sed '/^{{PAIRED}}$/d' shell.html > "$TMP/missing.html"
awk '{print; if ($0=="{{LANES}}") print}' shell.html > "$TMP/duplicate.html"
sed 's/{{PAIRED}}/{{UNKNOWN}}/' shell.html > "$TMP/unknown.html"
for bad in empty missing duplicate unknown; do
  if awk -f switchboard.awk counts.tsv "$TMP/$bad.html" > "$TMP/broken.html"; then
    echo "Malformed template accepted: $bad" >&2; exit 1
  fi
  test ! -s "$TMP/broken.html"
done
: > "$TMP/empty.tsv"
if awk -f switchboard.awk "$TMP/empty.tsv" shell.html > "$TMP/broken.html"; then
  echo 'Empty source accepted' >&2; exit 1
fi
test ! -s "$TMP/broken.html"
printf '%s\n' 'Passed: all malformed-template and empty-source checks reject without output.'
