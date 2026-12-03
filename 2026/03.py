"""Day 3: Foggy Forest

part 1: 29mins
Lots of c's and r's.

part 2: 1hr 19mins
Even more c's and r's.

Briefly considered rotating the grid and then using the part 1
implementation on each rotation, although struggled to get my head around
how that could work and decided that, if it were possible, I'd still get it
out quicker looking for squares based on manhatten distances between one
corner and the next.

Lost time towards the end by unwittingly bringing down a variable from
part 1 and using it in part 2.

I feel that this was quite invovled for a day 3 of 12 puzzle. Left me
wondering if there's a simpler approach that I didn't see...

POST_NOTE: part b shouldn't have to account for double counting. It double
counts actual squares as a result of ill-defining two sequential corners of
each actaul square - by considering two trees in the same row as a possible
square and then two trees in the same column as a different possible
square. See 03_rev2.py for a revised version. Also, see 03_rev.py for a
simpler version which uses `itertools.combinations` to evaluate possible
sequential corners.

total: 1hr 48mins
8350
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


def get_square(r1: int, c1: int, r2: int, c2: int) -> set[tuple[int, int]] | None:
    dist_1, dist_2 = abs(c2 - c1), abs(r2 - r1)
    r3 = r2 + dist_1  # down from 2
    c3 = c2 - dist_2  # left from 2
    if r3 > LAST_ROW_IDX or c3 < 0 or c3 not in rows_trees[r3]:
        return None
    r4 = r3 - dist_2  # up from 3
    c4 = c3 - dist_1  # left from 3
    if r4 < 0 or c4 < 0 or c4 not in rows_trees[r4]:
        return None
    return {(r1, c1), (r2, c2), (r3, c3), (r4, c4)}


squares: list[set[tuple]] = []  # record each square as a set to avoid double counting
# walk as for part 1. For each tree encountered, see if it's a corner of a
# rotated square with the 'next' corner to the right and/or below it.
for r1, row_trees in enumerate(rows_trees):
    for c1 in row_trees:
        for c2 in range(c1, LAST_COL_IDX + 1):
            for r2 in cols_trees[c2]:
                if r2 < r1 or (r1 == r2 and c1 == c2):
                    continue
                if (square := get_square(r1, c1, r2, c2)) is None:
                    continue
                if square not in squares:
                    squares.append(square)
print(len(squares))
