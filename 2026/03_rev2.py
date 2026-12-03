"""Day 3: Foggy Forest

Fixes the unnecessary double-counting in 03.py, and with it removes the
need to collect valid squares as a list of sets.

#grid
"""

from aocd import get_data

raw = get_data(day=3, year=2026)

rows = raw.splitlines()
# rows of trees, each row defined as index positions of trees in row
rows_trees = [[i for (i, c) in enumerate(r) if c == "#"] for r in rows]
LAST_ROW_IDX = len(rows_trees) - 1

# part 1
total = 0
# walk each row in turn, from left to right. For each tree that encounter
# consider if it's the top left corner of a square. This will cover all
# possible squares.
for r, row in enumerate(rows_trees):
    for i, c1 in enumerate(row):
        for c2 in row[i + 1 :]:  # look for possible top right corner
            d = c2 - c1
            r2 = r + d
            if r2 > LAST_ROW_IDX:
                continue
            total += c1 in rows_trees[r2] and c2 in rows_trees[r2]
print(total)

# part 2
cols_trees = [
    [r for r, row in enumerate(rows) if row[c] == "#"] for c in range(len(rows[0]))
]
LAST_COL_IDX = len(rows[0]) - 1


def is_square(r1: int, c1: int, r2: int, c2: int) -> bool:
    dist_1, dist_2 = abs(c2 - c1), abs(r2 - r1)
    r3 = r2 + dist_1  # down from 2
    c3 = c2 - dist_2  # left from 2
    if r3 > LAST_ROW_IDX or c3 < 0 or c3 not in rows_trees[r3]:
        return False
    r4 = r3 - dist_2  # up from 3
    c4 = c3 - dist_1  # left from 3
    return not (r4 < 0 or c4 < 0 or c4 not in rows_trees[r4])


# walk as for part 1. For each tree encountered, see if it's a corner of a
# rotated square with the 'next' corner to the right and below it.
total = 0
for r1, row_trees in enumerate(rows_trees):
    for c1 in row_trees:
        for c2 in range(c1, LAST_COL_IDX + 1):
            for r2 in cols_trees[c2]:
                if r2 < r1 or c2 <= c1:
                    continue
                total += is_square(r1, c1, r2, c2)
print(total)
