# Usage: awk -f switchboard.awk counts.tsv shell.html > index.html
BEGIN { FS = "\t" }
FILENAME == ARGV[1] {
  if (FNR == 1) {
    if ($0 != "label\tBART\tT5") { invalid=1; exit 2 }
    next
  }
  if (NF != 3 || ($1 != "BART" && $1 != "T5") || seen[$1]++ ||
      $2 !~ /^[0-9]+$/ || $3 !~ /^[0-9]+$/) { invalid=1; exit 2 }
  c[$1,"BART"] = $2 + 0
  c[$1,"T5"] = $3 + 0
  next
}
{
  template[++lines] = $0
  if ($0 == "{{REPORT}}" || $0 == "{{PAIRED}}" || $0 == "{{LANES}}") markers[$0]++
  else if ($0 ~ /^\{\{.*\}\}$/) invalid=1
}
END {
  if (invalid || markers["{{REPORT}}"] != 1 || markers["{{PAIRED}}"] != 1 ||
      markers["{{LANES}}"] != 1) exit 2
  bart = c["BART","BART"] + c["BART","T5"]
  t5 = c["T5","BART"] + c["T5","T5"]
  total = bart + t5
  correct = c["BART","BART"] + c["T5","T5"]
  if (seen["BART"] != 1 || seen["T5"] != 1 || bart != 496 || t5 != 506 || correct != 597) exit 2
  if (c["BART","BART"] != 285 || c["BART","T5"] != 211 || c["T5","BART"] != 194 || c["T5","T5"] != 312) exit 2
  majority = bart > t5 ? bart : t5
  for (i=1; i<=lines; i++) render(template[i])
}
function render(line) {
  if (line == "{{REPORT}}") {
    printf "<dl class=\"report\"><div><dt>Router</dt><dd>%.2f%%</dd><span>%d of %d</span></div><div><dt>Choose T5 every time</dt><dd>%.2f%%</dd><span>%d of %d</span></div><div><dt>Difference</dt><dd>%+.2f pp</dd><span>Same validation labels</span></div></dl>\n", 100*correct/total, correct, total, 100*majority/total, majority, total, 100*(correct-majority)/total
    return
  }
  if (line == "{{PAIRED}}") {
    printf "<dl class=\"paired\"><div><dt>Router fixes</dt><dd>%d</dd><small>Router right; always-T5 wrong</small></div><div><dt>Router breaks</dt><dd>%d</dd><small>Always-T5 right; router wrong</small></div><div><dt>Both right</dt><dd>%d</dd></div><div><dt>Both wrong</dt><dd>%d</dd></div></dl>\n", c["BART","BART"],c["T5","BART"],c["T5","T5"],c["BART","T5"]
    printf "<p>Net: %d − %d = <strong>%+d</strong> saved labels matched. This comparison is paired on the same rows, not an independent trial or evidence of summary quality.</p>\n", c["BART","BART"],c["T5","BART"],correct-majority
    return
  }
  if (line == "{{LANES}}") {
    lane("BART", "T5")
    lane("T5", "BART")
    return
  }
  print line
}
function lane(label, other,  good,bad,n,share) {
  good = c[label,label]; bad = c[label,other]; n = good + bad; share = 100*good/n
  printf "<details><summary><span><b>%s</b><small>%d reference labels</small></span><span class=\"rail\" aria-hidden=\"true\" style=\"--correct:%.3f%%\"></span><span class=\"route-score\">%.1f%% <small>matched</small></span></summary>", label,n,share,share
  printf "<div class=\"outcomes\"><p><strong>%d called %s</strong>Matched the saved reference label.</p><p><strong>%d called %s</strong>Disagreed with the saved reference label.</p></div></details>\n",good,label,bad,other
}
