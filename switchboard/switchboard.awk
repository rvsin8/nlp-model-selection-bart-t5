# Usage: awk -f switchboard.awk counts.tsv shell.html > index.html
BEGIN { FS = "\t" }
NR == FNR {
  if (FNR == 1) {
    if ($0 != "label\tBART\tT5") exit 2
    next
  }
  if (NF != 3 || ($1 != "BART" && $1 != "T5") || seen[$1]++ ||
      $2 !~ /^[0-9]+$/ || $3 !~ /^[0-9]+$/) exit 2
  c[$1,"BART"] = $2 + 0
  c[$1,"T5"] = $3 + 0
  next
}
FNR == 1 {
  bart = c["BART","BART"] + c["BART","T5"]
  t5 = c["T5","BART"] + c["T5","T5"]
  total = bart + t5
  correct = c["BART","BART"] + c["T5","T5"]
  if (seen["BART"] != 1 || seen["T5"] != 1 || bart != 496 || t5 != 506 || correct != 597) exit 2
  majority = bart > t5 ? bart : t5
}
{
  if ($0 == "{{REPORT}}") {
    printf "<dl class=\"report\"><div><dt>Router</dt><dd>%.2f%%</dd><span>%d of %d</span></div><div><dt>Choose T5 every time</dt><dd>%.2f%%</dd><span>%d of %d</span></div><div><dt>Difference</dt><dd>%+.2f pp</dd><span>Same validation labels</span></div></dl>\n", 100*correct/total, correct, total, 100*majority/total, majority, total, 100*(correct-majority)/total
    next
  }
  if ($0 == "{{LANES}}") {
    lane("BART", "T5")
    lane("T5", "BART")
    next
  }
  print
}
function lane(label, other,  good,bad,n,share) {
  good = c[label,label]; bad = c[label,other]; n = good + bad; share = 100*good/n
  printf "<details><summary><span><b>%s</b><small>%d reference labels</small></span><span class=\"rail\" aria-hidden=\"true\" style=\"--correct:%.3f%%\"></span><span class=\"route-score\">%.1f%% <small>matched</small></span></summary>", label,n,share,share
  printf "<div class=\"outcomes\"><p><strong>%d called %s</strong>Matched the saved reference label.</p><p><strong>%d called %s</strong>Disagreed with the saved reference label.</p></div></details>\n",good,label,bad,other
}
