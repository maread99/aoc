"""Day 4: Perilous Pier

Annoying. It was only when I saw part 2 that I realised how I should have
done part 1.

part 1: 1hr 38mins
16 minutes before I even wrote any code. Having studied the input realised
that it was possible to brute force each barcode by considering all
possible options of replacing the unknown ? with the letters that do appear
in the barcode (there's no point considering letters that don't appear).
The input is such that barcodes with the most unknowns (8 or 7 ?) all
solve as '1' as they have at the most one unknown letter. Those with 6 or
less unknows can be brute forced against all possible options.

part 2: 17mins
The way that I should have done part 1 - which only become apparent to me
(annoyingly immediately) on seeing the very long barcode. (Although I
probably only realised it in light of what I'd been doing on part 1).

`04_rev.py` shows how both parts should have been done from the off.

total: 1hr 55mins
7468
#sets  #batching  #zip
"""

import itertools
import math
import sys

from aocd import get_data

raw = get_data(day=4, year=2026)

# part 1
codes = raw.splitlines()

def len_shortest_pattern(code: str) -> int:
    for i in range(2, len(code) + 1):
        # batch the code and see how many batches are unique
        tups = set(itertools.batched(code, i))
        if len(tups) == 1:  # pattern with perfect fit
            return i
        if len(tups) == 2:  # could be a pattern and a remainder
            a, b = tups
            pat, rem = (a, b) if len(a) > len(b) else (b, a)
            if pat[:len(rem)] == rem:
                return i
    raise(Exception("Should have solved"))

# rename
def solve(code: str):
    knowns = set(code) - {"?"}
    # get all possible ways of using known letters in unknown places
    opts = list(itertools.product(knowns, repeat=code.count("?")))
    min_ = math.inf
    for opt in opts:
        code_lst = list(code)
        for ch in opt:
            code_lst[code_lst.index("?")] = ch
        min_ = min(min_, len_shortest_pattern("".join(code_lst)))
    return min_

total = 0
for code in codes:
    if len(set(code)) == 1 or (len(set(code)) == 2 and "?" in code):
        total += 1
    else:
        total += solve(code)

print(total)

# part 2

code = "".join(raw.splitlines())

# check each possible length for the pattern until find one that works
for i in range(1, len(code)):
    batches = itertools.batched(code, i)  # batch it up
    valid = True
    # for each position of the possible pattern, see if all batches have
    # the same character or a ? at that position. If they don't, break.
    for chrs in zip(*batches, strict=False):
        unique_chars = set(chrs)
        num = len(unique_chars)
        if not (num == 1 or (num == 2 and "?" in unique_chars)):
            valid = False
            break
    if valid:
        print(i)
        sys.exit()
