"""Day 9: Peaceful Parlor

Visualisation. See `09.py` for comment.
"""

import functools
import itertools
from collections import Counter

import colorama
from aocd import get_data
from colorama import Style

colors_fore = [
    colorama.Fore.BLACK,
    colorama.Fore.RED,
    colorama.Fore.GREEN,
    colorama.Fore.YELLOW,
    colorama.Fore.BLUE,
    colorama.Fore.MAGENTA,
    colorama.Fore.CYAN,
    colorama.Fore.WHITE,
]
colors_fore_ex = [
    colorama.Fore.LIGHTBLACK_EX,
    colorama.Fore.LIGHTRED_EX,
    colorama.Fore.LIGHTGREEN_EX,
    colorama.Fore.LIGHTYELLOW_EX,
    colorama.Fore.LIGHTBLUE_EX,
    colorama.Fore.LIGHTMAGENTA_EX,
    colorama.Fore.LIGHTCYAN_EX,
    colorama.Fore.LIGHTWHITE_EX,
]
colors_fore_all = colors_fore + colors_fore_ex
# colorama.Fore.RESET
colors_back = [
    colorama.Back.BLACK,
    colorama.Back.RED,
    colorama.Back.GREEN,
    colorama.Back.YELLOW,
    colorama.Back.BLUE,
    colorama.Back.MAGENTA,
    colorama.Back.CYAN,
    colorama.Back.WHITE,
]
colors_back_ex = [
    colorama.Back.LIGHTBLACK_EX,
    colorama.Back.LIGHTRED_EX,
    colorama.Back.LIGHTGREEN_EX,
    colorama.Back.LIGHTYELLOW_EX,
    colorama.Back.LIGHTBLUE_EX,
    colorama.Back.LIGHTMAGENTA_EX,
    colorama.Back.LIGHTCYAN_EX,
    colorama.Back.LIGHTWHITE_EX,
]
colors_back_all = colors_back + colors_back_ex
# colorama.Back.RESET
colors_style = [
    colorama.Style.DIM,
    colorama.Style.NORMAL,
    colorama.Style.BRIGHT,
]
# colorama.Style.RESET_ALL

colors = list(itertools.product(colors_fore_all, colors_back_all))
# remove same combinations of colors, for example yellow text on yellow background
colors = [e for e in colors if e[0][-2] != e[1][-2]]
colors = ["".join(e) for e in colors]
# add style
colors = list(itertools.product(colors, colors_style))
colors = ["".join(e) for e in colors]

raw = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

# raw = """...#..
# ......
# F...F.
# L..7..
# ......
# ...#..
# """

# raw = get_data(day=9, year=2026)

rows = raw.splitlines()

TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

UP = -1j
DOWN = 1j
LEFT = -1
RIGHT = 1
VECS = (UP, DOWN, LEFT, RIGHT)

# Create obstacles around the defined grid
assert len(rows) == len(rows[0]), (len(rows), len(rows[0]), rows)  # assert square
DIM = len(rows)

GRID = {}
for i in range(-1, DIM + 1):
    GRID[complex(-1, i)] = "#"
    GRID[complex(DIM, i)] = "#"
    GRID[complex(i, -1)] = "#"
    GRID[complex(i, DIM)] = "#"

for j, row in enumerate(rows):
    for i, t in enumerate(row):
        GRID[complex(i, j)] = t


def print_grid(grid: dict, n_rows=DIM, colored: dict[complex, str] | None = None):
    colored = {} if colored is None else colored
    s = ""
    for j in range(n_rows):
        s += "\n"
        for i in range(len(rows[0])):
            k = complex(i, j)
            c = grid[k]
            s += colored[k] + c + Style.RESET_ALL if k in colored else c
    print(s + "\n")


DIRS_FRM = {
    "F": {RIGHT, DOWN},
    "7": {LEFT, DOWN},
    "J": {UP, LEFT},
    "L": {UP, RIGHT},
    "-": {LEFT, RIGHT},
    "|": {UP, DOWN},
    ".": {UP, DOWN, LEFT, RIGHT},
    "#": {},
}


@functools.cache
def valid_neighbour(frm: str, d: complex, to: str) -> bool:
    """Query if tile type `frm` can be neighboured by type `to` in direction `d`?"""
    connect = d in DIRS_FRM[frm] and -d in DIRS_FRM[to]
    no_conflict = d not in DIRS_FRM[frm] and (
        to in [".", "#"] or -d not in DIRS_FRM[to]
    )
    return connect or no_conflict


def has_valid_neighbours(opt: str, pos: complex, grid: dict):
    """Query if all neighbours of `pos` are valid for trace type `opt`."""
    return (
        valid_neighbour(opt, UP, grid[pos + UP])
        and valid_neighbour(opt, RIGHT, grid[pos + RIGHT])
        and valid_neighbour(opt, DOWN, grid[pos + DOWN])
        and valid_neighbour(opt, LEFT, grid[pos + LEFT])
    )


TRACES = ("|", "-", "F", "7", "J", "L")
NON_TRACE = ("#", ".")


def fill_what_can(grid) -> dict:
    added = True
    while added:
        added = False
        for j, row in enumerate(rows):
            for i, _ in enumerate(row):
                pos = complex(i, j)
                t = grid[pos]
                if t != ".":
                    continue
                opts = []
                for opt in TRACES:
                    if has_valid_neighbours(opt, pos, grid):
                        opts.append(opt)
                        if len(opts) == 2:
                            break
                if len(opts) == 1:
                    if not added:
                        added = True
                    grid[pos] = opts.pop()
    return grid


def get_time(grid: dict) -> int:
    tot = 0
    for k, v in grid.items():
        if v not in ("#", "."):
            tot += TIMES[v] * (1 + int(abs(k.imag)) + int(k.real) * 1000)
    return tot


# part 1

GRID = fill_what_can(GRID)
print(get_time(GRID))

# part 2


def find_path_to_trace_end(grid, pos, pos_prev):
    """Return path from `pos_prev` -> `pos` to end of the trace.

    Returned path starts at `pos_prev` and ends at position of last trace.
    """
    path = [pos_prev, pos]
    while True:
        t = grid[pos]
        for d in DIRS_FRM[t]:
            pos_nxt = pos + d
            if pos_nxt != path[-2]:
                break
        pos_prev, pos = pos, pos_nxt
        t_nxt = grid[pos_nxt]
        if t_nxt == ".":
            return path
        path.append(pos_nxt)
    assert False


def get_trace_path(grid, pos):
    ds = DIRS_FRM[grid[pos]]
    paths = []
    for d in ds:
        nxt_pos = pos + d
        nxt_t = grid[nxt_pos]
        paths.append(
            [pos] if nxt_t == "." else find_path_to_trace_end(grid, nxt_pos, pos)
        )
    return paths[1][::-1] + paths[0][1:]


def get_paths(grid):
    """Return all paths in a grid."""
    seen = set()
    paths = []
    for j, row in enumerate(rows):
        for i, _ in enumerate(row):
            pos = complex(i, j)
            t = grid[pos]
            if t in TRACES and pos not in seen:
                path = get_trace_path(grid, pos)
                seen |= set(path)
                paths.append(path)

    colored = {}
    for i, path in enumerate(paths):
        col = colors[i % len(colors) - 1]
        colored |= {pos: col for pos in path}

    return paths, colored


def pos_by_path(grid: dict[complex, str], path: list[complex], idx: int) -> complex:
    """Get a position that a path leads to.

    Note that if path has length 1 then will consistently return different
    ends for different idx values.

    Parameters
    ----------
    grid
        Grid on which path based.
    path
        Path from which to get position that path leads to.
    idx
        0 to get position that the 'start' of the path leads to.
        -1 to get position that the 'end' of the path leads to.
    """
    pos = path[idx]
    ds = list(DIRS_FRM[grid[pos]])
    if len(path) == 1:
        return pos + ds[idx]
    for d in ds:
        if pos + d not in path:
            break
    return pos + d


def get_single_valid_option(grid, pos) -> str:
    """Returns any single valid option for `pos` in `grid`

    Returns empty string if there is more than one valid option.

    Raises assertion error if there is no valid option.
    """
    opts = []
    for opt in TRACES:
        if has_valid_neighbours(opt, pos, grid):
            opts.append(opt)
            if len(opts) == 2:
                return ""
    assert opts, opts
    return opts[0]


def extend_paths(GRID, paths):
    """Fill in what can by way of extending paths (see module doc)."""
    for path in paths:
        a, b = pos_by_path(GRID, path, 0), pos_by_path(GRID, path, -1)
        if a - b not in VECS:
            continue  # path's don't terminate in adjacent cells
        # block path's connection to itself
        grid_a, grid_b = GRID | {b: "#"}, GRID | {a: "#"}
        prev_path_len = -1
        a_live, b_live = True, True
        while len(path) != prev_path_len:
            prev_path_len = len(path)
            while a_live and (opt := get_single_valid_option(grid_a, a)):
                GRID[a] = opt
                path.insert(0, a)
                a = pos_by_path(GRID, path, 0)
                if GRID[a] != ".":
                    a_live = False
                    break
                grid_b[a] = "#"
            while b_live and (opt := get_single_valid_option(grid_b, b)):
                GRID[b] = opt
                path.append(b)
                b = pos_by_path(GRID, path, -1)
                if GRID[b] != ".":
                    b_live = False
                    break
                grid_a[b] = "#"
    return GRID

while Counter(GRID.values())["."]:
    paths, colored = get_paths(GRID)
    print_grid(GRID, colored=colored)
    GRID = extend_paths(GRID, paths)
    GRID = fill_what_can(GRID)

print_grid(GRID, colored=colored)
print(get_time(GRID))
