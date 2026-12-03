"""Day 3: Foggy Forest

...far simpler to just go over all the combinations of two trees (which I
did in `03.py`, albeit in a more convoluted manner). Saw quite a few people
adopt this approach, including hyperneutrino and Jonathan Paulson:
    https://github.com/hyperneutrino/advent-of-code/blob/main/2026/day-03/part-2.py
    https://github.com/jonathanpaulson/AdventOfCode/blob/master/2026/3.py
Note that hyperneutrino evalutes the other coordinates slightly differently
and halves the result.

#sets  #combinations
"""

from itertools import combinations

from aocd import get_data

raw = get_data(day=3, year=2026)

rows = raw.splitlines()
trees = set()
for j, row in enumerate(rows):
    for i, c in enumerate(row):
        if c == "#":
            trees.add((j, i))

# part 1
total = 0
for (r1, c1), (r2, c2) in combinations(trees, 2):
    d = abs(c2 - c1)
    total += (r1 == r2) and (r1 + d, c1) in trees and (r1 + d, c2) in trees
print(total)

# part 2
total = 0
for (r1, c1), (r2, c2) in combinations(sorted(trees), 2):
    if c2 <= c1:
        continue
    dr, dc = r2 - r1, c2 - c1
    r3, c3 = r2 + dc, c2 - dr  # down left from 2
    r4, c4 = r3 - dr, c3 - dc  # up left from 3
    total += {(r3, c3), (r4, c4)} < trees
print(total)
