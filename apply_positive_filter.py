#!/usr/bin/env python3

import sys
import csv
import nltk
import re
from datetime import datetime

positive_filter = set(line.strip() for line in open('positive_filter.txt'))

##
# output columns are:
# 0 - 'post_id'
# 1 - 'author'
# 2 - 'subreddit'
# 3 - created year
# 4 - 'created_at' (rfc3339)
# 5 - 'created_utc' (seconds after epoch)
# 6 - timezone offset
# 7 - 'score'
# 8 - 'upvote_ratio'
# 7 - bag of words - space-delimited
# 8 - 'title'
# 9 - 'text'
## 

reader = csv.reader(sys.stdin)
writer = csv.writer(sys.stdout)
writer.writerow([
    'post_id',
    'author',
    'subreddit',
    'created_year',
    'created_at',
    'created_utc',
    'timezone_offset',
    'score',
    'upvote_ratio',
    'bag_of_words',
    'title',
    'text'
])
for row in reader:
    # empty input
    if len(row) == 0: continue

    # extract the bag of words as a set
    bow = set(row[7].split())
    # if there is any overlap (non-empty difference), then we match
    if bow - positive_filter:
        # if we match, write out the record
        writer.writerow(row)

