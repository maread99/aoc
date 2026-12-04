"""Day 4: Perilous Pier

Uses the 04.py part 2 approach throughout.

#sets  #batching  #zip
"""

import itertools

from aocd import get_data

raw = get_data(day=4, year=2026)

def solve(code:str) -> int:
    # check each possible length for the pattern until find one that works
    for i in range(1, len(code) + 1):
        batches = itertools.batched(code, i)  # batch it up
        valid = True
        # for each position of the possible pattern, see if all batches have
        # the same character or a ? at that position. If they don't, break.
        for chrs in zip(*batches, strict=False):
            unique_chars = set(chrs)
            unique_chars.discard("?")
            if len(unique_chars) > 1:
                valid = False
                break
        if valid:
            return i
    raise("Should have solved.")

# part 1
codes = raw.splitlines()
print(sum(solve(code) for code in codes))

# part 2
code = "".join(raw.splitlines())
print(solve(code))
