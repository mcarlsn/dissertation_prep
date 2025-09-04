#!/usr/bin/env python3

import sys
import csv


## TODO document the expected data structure
reader = csv.reader(sys.stdin)

collector = dict()
for row in reader:
    words = row[5].split(" ")
    for w in words:
        collector[w] = None
all_words = list(collector.keys())
all_words.sort()
for w in all_words:
    print(w)
