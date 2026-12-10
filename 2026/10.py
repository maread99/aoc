"""Day 10: Icy Expanse

part 1: 34mins
Identified it straight away as a shortest path. Lost time with silly bugs.

part 2: 6hr or there abouts
Quite a few more silly bugs during the implementation (including within
verifications). First adapted the part 1 solution. At some point decided
that there was optimisation to be had from knowing how far the robots were
from the shelters so built a map of that info. Then came round to using a
heap to keep at the front of the queue those paths that were, on aggregate,
closer to the solution. Introduced some path cutting optimisations to get
it over the line, including one ('continue if agg_dist_nxt > agg_dist)
which doesn't strictly solve precisely (although it did for my data, it
doesn't for the third example), but it does provide for getting on a 'close
enough' value that a precise run can then use (as a 'gotta be this value
or lower') to get out the actual answer reasonably quickly - 30s on my
machine.

I suspect that if I revised basic graph algos for an hour before starting
AOC each year I'd save myself 15+ hours actually doing it.

total: 6hr 30mins or there abouts
#heap  #BFS
4125
"""

import heapq
import math
from collections import deque

from aocd import get_data

raw = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

# raw = get_data(day=10, year=2026)

# Direction vectors
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
VECS = (UP, DOWN, LEFT, RIGHT)

blocks = raw.split("\n\n")

# one item per block
# each item (robots, shelters, crystals)
INFO: list[tuple[set, set, set]] = []
for block in blocks:
    robots = []
    shelters = []
    crystals = set()
    for i, col in enumerate(zip(*block.splitlines())):
        for j, c in enumerate(col):
            pos = i, j
            if c == "@":
                robots.append(pos)
            elif c == "S":
                shelters.append(pos)
            elif c == "#":
                crystals.add(pos)
    INFO.append((robots, shelters, crystals))


def get_path(r: tuple[int, int], shelters, crystals):
    queue = deque([[r]])
    while True:
        path = queue.popleft()
        pos = path[-1]
        for v in VECS:
            pos_nxt = pos[0] + v[0], pos[1] + v[1]
            if pos_nxt in path:
                continue
            if pos_nxt in shelters:
                return path + [pos_nxt]
            if pos_nxt in crystals:
                continue
            queue.append(path + [pos_nxt])


# part 1

tot = 1
for rs, s, c in INFO:
    lens = 0
    for r in rs:
        path = get_path(r, s, c)
        lens += len(path) - 1
    tot *= lens

print(tot)


# part 2


def complete_cache(cache: dict, crystals) -> dict:
    seen = set(cache)
    stack = list(seen)
    while stack:
        loc = stack.pop()
        seen.add(loc)
        for d in VECS:
            loc_nxt = loc[0] + d[0], loc[1] + d[1]
            if loc_nxt not in seen and loc_nxt not in crystals:
                cache[loc_nxt] = cache[loc] + 1
                stack.append(loc_nxt)
    return cache

def get_combined_path(robots, shelters, crystals, caches, min_ = None):
    dists = [caches[i][r] for i, r in enumerate(robots)]
    agg_dist = sum(dists)
    heap = [(agg_dist, dists, 0, tuple(robots))]
    seen = {}
    ROUGH = min_ is None
    min_ = math.inf if min_ is None else min_
    while heap:
        agg_dist, dists, n, positions = heapq.heappop(heap)
        n += 1
        # before they can all get into shelters going to need to add a number of
        # instructions equal to at least the maximum distance that any robot is from its
        # shelter, i.e. can ignore if n + this distance is greater than the current min
        if n + max(dists) > min_:
            continue
        if n >= seen.get(positions, math.inf):
            # been here before at a lower, or same, number of instructions. Ignore.
            continue
        for v in VECS:
            positions_nxt = tuple([
                (pos[0] + v[0], pos[1] + v[1])
                if (pos[0] + v[0], pos[1] + v[1]) not in crystals
                else pos
                for pos in positions
            ])
            if all(p in shelters for p in positions_nxt):
                min_ = min(min_, n)
                continue
            if n >= seen.get(positions_nxt, math.inf):
                continue
            dists_nxt = [caches[i][p] for i, p in enumerate(positions_nxt)]
            agg_dist_nxt = sum(dists_nxt)

            if ROUGH and agg_dist_nxt > agg_dist:  # see note further below
                continue

            heapq.heappush(heap, (agg_dist_nxt, dists_nxt, n, positions_nxt))
        seen[positions] = n
    return min_

lens = 0
tot = 1
for rs, shelters, crystals in INFO:
    # for each robot create a cache with key as position and value as
    # distance to robot's shelter. Cache covers all locations where the
    # robot can get to.
    caches: list[dict[tuple[int, int], int]] = []
    for r in rs:
        path = get_path(r, shelters, crystals)
        path.reverse()
        cache = {loc: i for i, loc in enumerate(path)}
        cache = complete_cache(cache, crystals)
        caches.append(cache)

    # Running it twice here offers a minor optimisation (reduces execution time
    # from 48s to 30s). The first run assumes that the aggregated distances
    # of the robots from their shelters should never increase, although at
    # least in the third example this isn't the case. What the first run
    # provides for is getting out an answer relatively quickly (even if it
    # migth be a bit over the actual answer) and that answer can in turn serve
    # as the starting minimum for the next, precise, run - which allows it to
    # run quicker by pruning pointless paths earlier.
    n_rough = get_combined_path(rs, shelters, crystals, caches)
    n = get_combined_path(rs, shelters, crystals, caches, n_rough)
    tot *= n

print(tot)
