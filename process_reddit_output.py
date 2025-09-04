#!/usr/bin/env python3

import sys
import csv
import nltk
import re
from datetime import datetime

nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")

## works to filter out from the source.
stop_words = set(nltk.corpus.stopwords.words('english'))\
    .union(set(line.strip() for line in open('local_stop_words.txt')))

## list of regular expressions identifying stop-words
stop_patterns = [ re.compile(p) for p in [
    r"^$", # empty string
    r"\d+", # number-only 
    r"\w?\'\w+", # optional single letter followed by apostrophy+letters - typically "n't"
    r"^[!\"#$%&'()*+,-./:;<=>?@\[\]^_~’`\|…\‘\“\”–—]+$", # punctualtion-only
    r"^\w+=\w+$" # url paramaters like "size=100"
]]

negative_filter = set(line.strip() for line in open('negative_filter.txt'))

# reddit CSV assumed data format:
# 0 - 'UNK'
# 1 - 'author'
# 2 - 'text' -- appears to be empty
# 3 - 'post_id'
# 4 - 'subreddit'
# 5 - 'title'
# 6 - 'selftext'
# 7 - 'created_at' (rfc3339)
# 8 - 'created_utc' (seconds after epoch)
# 9 - 'score'
# 10 - 'upvote_ratio'
# 11 - 'flair'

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
seen_messages = set()
for row in reader:
    # empty input
    if len(row) == 0: continue

    # any deleted message
    if row[1] == "[deleted]" or row[5] == "[deleted by user]" or row[6] == "[removed]": continue

    # included to remove duplicate messages
    if row[3] in seen_messages: continue
    seen_messages.add(row[3])

    ## Note: tokenization fails for no space after sentence period and next word. Should investigate.
    ## also, words with "/" between with no spaces treated as one word.
    title_toks = [w.lower() for w in nltk.tokenize.word_tokenize(row[5])]
    body_toks = [w.lower() for w in nltk.tokenize.word_tokenize(row[6])]
    # combine title and body toks into a dict to remove duplicates yet maintain ordering
    toks = [ w for w in (dict.fromkeys(title_toks) | dict.fromkeys(body_toks)).keys() 
             if (w not in stop_words and not(any([p.match(w) for p in stop_patterns]))) ]

    row[8] = int(float(row[8])) if row[8] else row[8]
    created_at_utc = datetime.fromtimestamp(row[8]) if row[8] else None
    created_at_local = datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S") if row[7] else None
    year = created_at_utc.year if created_at_utc else (
        created_at_local.year if created_at_local else "")
    local_time_offset = created_at_local - created_at_utc if created_at_utc and created_at_local else None
    
    # output if we have tokens and the message does not match a negative_filter word
    if len(toks) > 0 and not any([t in negative_filter for t in toks]):
        ## todo sort out time stuff
        out_row = [
            row[3], 
            row[1], 
            row[4], 
            year, 
            row[7], 
            row[8], 
            local_time_offset,
            row[9], 
            row[10], 
            " ".join(toks), 
            row[5], 
            row[6]
        ]
        writer.writerow(out_row)


