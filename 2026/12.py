"""Day 12: Unfathomable Workshop

part 1: 8hs or so
Worked though it slowly but surely, even wrtting out the nature of each
recursive map, for example "┬" where the map could only be entered / exited
on the left, right and down sides (the recursive maps follow the general
patter of the mundane maps in so much each side has only door in/out, and
the doors in the middle).

Change the `PRINT_MAPS` global to True to print the resursive maps
schematics.

part 2:
Still got to return to complete part 2 for three previous days..

3600 (total of silver and gold stars, i.e. number who had completed 12)
5871 (when actually completed last part of last puzzle (7) on day 18!)
#BFS  #recursion
"""

import math
from collections import deque

from aocd import get_data

raw = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

# raw = get_data(day=12, year=2026)

ROOMS: dict[str : (str, str)] = {}  # room name, recursive, mundane
rooms = raw.split("\n\n\n")
for room in rooms:
    name, recursive, mundane = room.split("\n\n")
    ROOMS[name[-3]] = (recursive, mundane)

UP = -1j
DOWN = 1j
LEFT = -1
RIGHT = 1
VECS = (UP, DOWN, LEFT, RIGHT)

DFLT = {
    UP: math.inf,
    RIGHT: math.inf,
    DOWN: math.inf,
    LEFT: math.inf,
}

PATHS = {}

for name, (_recursive, mundane) in ROOMS.items():
    rows = mundane.splitlines()
    assert len(rows) == len(rows[0])  # assert square, i.e. both axis have same DIM
    LIMIT = len(rows) - 1
    MID = len(rows) // 2

    WALL = set()
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "#":
                WALL.add(complex(i, j))

    # as exit direction : location
    DOORS = {
        complex(MID, 0): UP,
        complex(LIMIT, MID): RIGHT,
        complex(MID, LIMIT): DOWN,
        complex(0, MID): LEFT,
    }

    for loc, ed in DOORS.items():
        assert loc not in WALL, loc
        WALL.add(loc + ed)  # block exit

    # distance from door to door
    ROOM_PATHS = {
        UP: DFLT.copy(),
        RIGHT: DFLT.copy(),
        DOWN: DFLT.copy(),
        LEFT: DFLT.copy(),
    }

    for loc, door in DOORS.items():
        queue = deque([(loc, 0)])
        seen = set()
        while queue:
            pos, n = queue.popleft()
            if pos in seen:
                continue
            seen.add(pos)
            for d in VECS:
                pos_nxt = pos + d
                if pos_nxt in seen or pos_nxt in WALL:
                    continue
                if pos_nxt in DOORS:
                    # additional +1 is the extra step to exit room
                    ROOM_PATHS[door][DOORS[pos_nxt]] = n + 1 + 1
                    continue
                queue.append((pos_nxt, n + 1))

    PATHS[name] = ROOM_PATHS

ROOM_SYMB_MUNDANE = {}
for name, room_paths in PATHS.items():
    up, right, down, left = [
        min(room_paths[d].values()) != math.inf for d in (UP, RIGHT, DOWN, LEFT)
    ]
    c = ""
    if not any((up, right, down, left)):
        c += "#"
    if all((up, right, down, left)):
        c += "┼"
    if all((up, down)) and not any((right, left)):
        c += "│"
    if all((right, left)) and not any((up, down)):
        c += "─"
    if all((up, right)) and not any((down, left)):
            c += "└"
    if all((down, right)) and not any((up, left)):
            c += "┌"
    if all((down, left)) and not any((up, right)):
            c += "┐"
    if all((up, left)) and not any((down, right)):
            c += "┘"
    if all((left, right, down)) and not up:
            c += "┬"
    if all((left, right, up)) and not down:
            c += "┴"
    if all((up, down, right)) and not left:
            c += "├"
    if all((up, down, left)) and not right:
            c += "┤"
    assert len(c) == 1
    ROOM_SYMB_MUNDANE[name] = c

PRINT_MAPS = False

if PRINT_MAPS:
    for name, (rec, _mundane) in ROOMS.items():
        print(f'\n"{name}"\n')
        for row in rec.splitlines():
            print("".join(ROOM_SYMB_MUNDANE[c] for c in row))


# Find shortest paths from every door to every door through the recursive
# map with every cell deployed in mundane mode

EXIT_DIRS = {
    "#": set(),
    "┼": {UP, DOWN, LEFT, RIGHT},
    "│": {UP, DOWN},
    "─": {LEFT, RIGHT},
    "└": {UP, RIGHT},
    "┌": {RIGHT, DOWN},
    "┐": {DOWN, LEFT},
    "┘": {LEFT, UP},
    "┬": {LEFT, RIGHT, DOWN},
    "┴": {LEFT, RIGHT, UP},
    "├": {UP, DOWN, RIGHT},
    "┤": {UP, DOWN, LEFT},
}

ROOM_EXIT_DIRS_MUNDANE = {room: EXIT_DIRS[ROOM_SYMB_MUNDANE[room]] for room in ROOMS}

def valid_move(frm: str, vec: complex, to: str) -> bool:
    """Query if a move from one room to another is valid."""
    return vec in ROOM_EXIT_DIRS_MUNDANE[frm] and -vec in ROOM_EXIT_DIRS_MUNDANE[to]

def get_paths(paths_below: dict):
    PATHS = {}

    for name, (recursive, _mundane) in ROOMS.items():
        rows = recursive.splitlines()
        assert len(rows) == len(rows[0])  # assert square, i.e. both axis have same DIM
        LIMIT = len(rows) - 1
        MID = len(rows) // 2

        ROOM_MAP = {}
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                ROOM_MAP[complex(i, j)] = c

        # as exit direction : location
        DOORS = {
            complex(MID, 0): UP,
            complex(LIMIT, MID): RIGHT,
            complex(MID, LIMIT): DOWN,
            complex(0, MID): LEFT,
        }

        # distance from door to door
        ROOM_PATHS = {
            UP: DFLT.copy(),
            RIGHT: DFLT.copy(),
            DOWN: DFLT.copy(),
            LEFT: DFLT.copy(),
        }

        # NOTE counts from entry cell through to cell before exit, both inclusive
        for loc, door in DOORS.items():
            # evaluate the count on leaving the cell, i.e. when know how
            # travelled through it...
            queue = deque([(loc, door, 0)])
            seen = {}
            while queue:
                pos, door_entered, n = queue.popleft()
                if seen.get(pos, math.inf) <= n:
                    continue
                seen[pos] = n
                for d in VECS:
                    # TODO: might it even be that the 'scores' have to take a recursive
                    # function that holds the cache?
                    pos_nxt = pos + d
                    if pos_nxt.real in [-1, LIMIT + 1] or pos_nxt.imag in [-1, LIMIT + 1]:
                        continue
                    if not valid_move(ROOM_MAP[pos], d, ROOM_MAP[pos_nxt]):
                        continue
                    n_nxt = n + paths_below[ROOM_MAP[pos]][door_entered][d]
                    if seen.get(pos_nxt, math.inf) <= n_nxt:
                        continue
                    if pos_nxt in DOORS:
                        door_d = DOORS[pos_nxt]
                        # -d for 'door entered' as will enter the last cell in the opposite
                        # direction from which left the cell immediately before the door
                        # door_d as moving on to first cell of next room will always be in
                        # the same direction as the door's definition
                        exit_cell_count = paths_below[ROOM_MAP[pos_nxt]][-d][door_d]
                        ROOM_PATHS[door][DOORS[pos_nxt]] = n_nxt + exit_cell_count
                        continue
                    # NB door entered for next cell will be the negative of the direction
                    # from which exited the current cell
                    queue.append((pos_nxt, -d, n_nxt))

        PATHS[name] = ROOM_PATHS
    return PATHS

paths = get_paths(PATHS)

for _ in range(8):
    paths = get_paths(paths)

print(f"{paths["T"][LEFT][RIGHT] - 1}")
