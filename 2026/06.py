"""Day 6: Obscured Airfield

part 1: 32mins
Worked from the outside in, peeling layers off the onion until just left
with the middle.

part 2: 5hrs 28mins
It's as it is here because that's how I did it - NOT becuase it's a good
solution. I went completely around the houses by digging myself a hole and
just kept digging until I found a way out of it.

(Having reviewed solutions elsewhere, I'm no longer thinking 'this is
absolutely terrible'. It's certainly not the best way to do it, but it is a
way of getting there.)
(Intention is to try out a solution (06_alt.py) based on distances between
nodes, which seems to be the way most people have solved.)

Notes
-----
I thought I should assume that my r and c were the other way around to the
axis that the reference coords were based on. Before I tidied up I had the
`compare` function also comparing to the `TARGET` coords swapped around,
i.e. (30, 47) instead of (47, 30). Not sure if this was a valid concern or
if it would have always come out in flips and rotations...

...orignally planned to also check flipped versions of the `GRID` although
got a consistent match by just rotating. Not sure if my solution here is
universal or if some inputs might require some combination of flipping and
rotating.

total: 6hrs dead
#grid  #graph
8412
"""

import sys
from collections import defaultdict, deque

from aocd import get_data

raw = get_data(day=6, year=2026)

CONNS = defaultdict(set)
for line in raw.splitlines():
    first, rest = line.split("-")
    frm, to = int(first), list(map(int, rest.split(",")))
    CONNS[frm] |= set(to)
    for c in to:
        CONNS[c].add(frm)

# part 1
rem = set(CONNS)
seen = set()
layers = []  # layers required for how I solved part 2
layers_corners = []  # layers_corners required for how I solved part 2
while len(rem) > 1:
    outer = set()
    corners = set()
    for k in rem:
        num = len([conn for conn in CONNS[k] if conn not in seen])
        if num < 4:
            outer.add(k)
            if num == 2:
                corners.add(k)
    rem -= outer
    seen |= outer
    layers.append(outer)
    layers_corners.append(corners)

part_1 = rem.pop()
print(part_1)

# part 2

# Evaluate the diagonals from each outer corner to the center. Note that the
# 4 diagonals in `diags` are not in any order relative to each other.
diags = [[corner] for corner in layers_corners[0]]
for i, layer_corners in enumerate(layers_corners[1:]):
    outer_corners = layers_corners[i]
    for corner in layer_corners:
        for o_corner in outer_corners:
            if CONNS[o_corner].isdisjoint(CONNS[corner]):
                continue
            idx = next((j for j, diag in enumerate(diags) if o_corner in diag))
            diags[idx].append(corner)
            break

# Evaluate the vertical and horizontal lines that run through the center, from the
# center out. Note that the 4 orthogonal lines out from the center (in `orthos`)
# are not in any order relative to each other.
orthos = [[v] for v in CONNS[part_1] if v not in layers_corners[-1]]
for layer in reversed(layers[:-1]):
    for ortho in orthos:
        end = ortho[-1]
        for conn in CONNS[end]:
            if conn in layer:
                ortho.append(conn)
                break


def walk_layer(layer: set, origin: int) -> list:
    """Return a path around a layer from a point on the layer"""
    path = [origin]
    origin = layer.remove(origin)
    for conn in CONNS[origin]:
        if conn in layer:
            path.append[origin]
        break
    while layer:
        end = path[-1]
        nxt = next(conn for conn in CONNS[end] if conn in layer)
        path.append(nxt)
        layer.remove(nxt)
        if nxt == origin:
            break
    return path


# get the path around the innermost layer (the lights that are connected
# directly to the central light), starting at an arbitrary corner which
# is taken as the origin.
origin = next(iter(layers_corners[-1]))
path_innermost = walk_layer(layers[-1].copy(), origin)

# order the orthogonals (according to the innermost path)
orthos.sort(key=lambda ortho: path_innermost.index(ortho[0]))
# find the diagonal that goes through the origin
diag = next(diag for diag in diags if diag[-1] == origin)
paths = [path_innermost]
# evaluate a path for every layer (working from the second innermost out), in
# each case starting from the same diagonal and starting in the same direction,
# such that all paths are aligned.
for i, (origin, layer) in enumerate(
    zip(list(reversed(diag))[1:], list(reversed(layers[:-1])), strict=True)
):
    assert origin in layer
    p = walk_layer(layer.copy(), origin)
    if p.index(orthos[0][i + 1]) > p.index(orthos[1][i + 1]):
        # not in the required direction, so swap the direction...
        p = [origin] + list(reversed(p[1:]))
    paths.append(p)

paths.reverse()  # order paths outermost first

# and after all that, create a grid from the paths data
GRID = {}
for offset, p_ in enumerate(paths):
    p = deque(p_)
    len_side = len(p) // 4  # actual len side - 1
    LIMIT = len_side + offset
    for n in range(offset, LIMIT):
        v = p.popleft()
        GRID[v] = (offset, n)
    for n in range(offset, LIMIT):
        v = p.popleft()
        GRID[v] = (n, LIMIT)
    for n in range(LIMIT, offset, -1):
        v = p.popleft()
        GRID[v] = (LIMIT, n)
    for n in range(LIMIT, offset, -1):
        v = p.popleft()
        GRID[v] = (n, offset)
    assert len(p) == 0, f"{len(p)=}"

LEN = (len(layers[0]) // 4) + 1
GRID[part_1] = (LEN // 2, LEN // 2)  # add center


# Not used
def flip(coords, horiz=True) -> tuple[int, int]:
    r, c = coords
    if horiz:
        return (r, LEN - 1 - c)
    return (LEN - 1 - r, c)


def rotate(coords) -> tuple[int, int]:
    """Rotate coords 90 degrees around the center."""
    r, c = coords
    dr, dc = r - LEN // 2, c - LEN // 2
    if dr <= 0 and dc >= 0:
        r = r + abs(dr) + abs(dc)
        c = LEN // 2 + abs(dr)
    if dr >= 0 and dc >= 0:
        c = c - abs(dr) - abs(dc)
        r = LEN // 2 + abs(dc)
    if dr >= 0 and dc <= 0:
        r = r - abs(dr) - abs(dc)
        c = LEN // 2 - abs(dr)
    if dr <= 0 and dc <= 0:
        c = c + abs(dr) + abs(dc)
        r = LEN // 2 - abs(dc)
    return r, c


# The light with ID 1 goes at coordinates 47,30
# The light with ID 2 goes at coordinates 29,59
# The light with ID 3 goes at coordinates 56,35
TARGET = [(47, 30), (29, 59), (56, 35)]


def compare(vs: list[tuple[int, int]]):
    """Compare evaluated coords for IDs 1, 2 and 3 against the reference coords.

    If the difference between the passes `vs` and the reference coords is the same
    for each ID, then returns the difference. Otherwise returns None.
    """
    diffs = [(tr - vr, tc - vc) for (vr, vc), (tr, tc) in zip(vs, TARGET, strict=True)]
    if all(len(set(axis_diffs)) == 1 for axis_diffs in zip(*diffs, strict=True)):
        return diffs[0]
    return None


vs = [GRID[1], GRID[2], GRID[3], GRID[2026]]

for _ in range(4):
    vs = [rotate(v) for v in vs]
    diffs = compare(vs[:-1])
    if diffs is not None:
        print(f"{vs[-1][0] + diffs[0]},{vs[-1][1] + diffs[1]}")
        sys.exit()
