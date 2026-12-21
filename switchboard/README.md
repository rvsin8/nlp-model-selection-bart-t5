# BART or T5? — Model Switchboard

Open `index.html` locally. Expand either row to see the two possible destinations and their counts. This interface restates the saved confusion-matrix figure and classification report; it does not run the router or reproduce the upstream label assignment.

To rebuild, use POSIX awk:

```sh
awk -f switchboard.awk counts.tsv shell.html > index.html
sh test.sh
```

The majority comparator is derived directly from the same saved validation labels (506 T5 out of 1,002). It is not an independently run model. No product names, customer reviews, narratives, or upstream scoring data are embedded.
