"""Day 5: Rhythmic Factory

part 1: 40mins
Went with a brute force solution with no thought to what's actually going
on. Was always likely to come a cropper on part 2, and I did.

part 2: 46mins
I wondered about a graph but struggled to see past the 'any number of
buttons'. Thought about looking at it the other way around and seeing if
there was a way to prove that a number between 0 and 9999 couldn't come up.
Then reaslised it for what it was - a simple walk, ignoring all paths that
hit a value that's been seen before.

total: 1hr 26mins.
6311
#product  #DFS
"""

import itertools
from collections.abc import Callable

from aocd import get_data

raw = "[9] [*9] [/2] [1->9] [oct] [bksp]"

# raw = get_data(day=5, year=2026)

buts = raw.split(" ")
NUM_BUTS = len(buts)


def get_lambda(but: str) -> Callable[[int], int]:
    if but == "[oct]":
        return lambda num: int(f"{num:o}")
    if but == "[bksp]":
        return lambda num: 0 if num < 10 else int(str(num)[:-1])
    if len(but) == 3:
        return lambda num: int(str(num) + but[1])
    if but[2:-2] == "->":
        return lambda num: int(str(num).replace(but[1], but[-2]))
    if but[1] == "*":
        return lambda num: num * int(but[-2])
    if but[1] == "/":
        return lambda num: num // 2
    assert False


OPS = [get_lambda(but) for but in buts]

# part 1
opts = itertools.product(range(NUM_BUTS), repeat=3)
values = {0}
for buts in opts:
    d = 0
    for b in buts:
        d = OPS[b](d)
        values.add(d)

print(sum(values))

# part 2
seen = {0}
stack = [0]
while stack:
    v = stack.pop()
    for i in range(NUM_BUTS):
        v_nxt = OPS[i](v)
        if len(str(v_nxt)) > 4 or v_nxt in seen:
            continue
        seen.add(v_nxt)
        stack.append(v_nxt)

print(sum(seen))
