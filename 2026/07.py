"""Day 7: Lava Flows

No `z3`, no `sympy`, immediate answer.

part 1: 1hr 11mins
Messed around trying to record the instructions as lambda rather than just
executing directly from interpreting the string.

part 2: A very long time, coming back to it more than once
For me this was the 'this just isn't Christmas' puzzle of 2026...

Early on my thoughts went towards solving a graph / simultaneous equations,
although I hoped to avoid that. Explored various avenues that looked
promising, each leading to a better understanding of the graph, and many to
a simplification of it. When I mapped locations to the instructions I saw
the likes of:
 'WGTJMW': ['WSK is between BMQDB and WGTJMW',
            'SQNWBS is between BMQDB and WGTJMW'],
And:
 'NMQPD': ['QTQD is +116,-252 from NMQPD',
           'QSPD is +116,-252 from NMQPD'],

Clearing these aliases provided for getting out a handful of further
locations (and thinking about it, maybe not even that), but (against my
naive expectations) left the majority of the graph unresolved. There were
also a number of dead ends that could be cleared away.

I then mapped each location to its neighbours and used `bqplot.Graph` to
visualise what was going on (`07_vis.py`). I interrogated the graph pretty
thoroughly but couldn't find any combination of rules that would allow for
getting anything further out - thought I'd seen something various times
only to find that there was just never enough information. Eventually
accepted it was going to come down to a system of equations but, having
spent way too much time on it already, reluctantly decided to have a peek
at what others had done to see if I was barking up the wrong tree; it
looked like I was on the well-trodden track - I saw z3 appearing at the top
of most scripts and those that hadn't used it had made comments of dispair.
So, it was going to have to be something based on a system of equations, or
at least that's what I had thought...

I'd already identified a lot of parallel paths that could be consolidated
to single routes but wasn't sure whether it was worth trying to clean them
up. Not wanting to spend much more fruitless time I, again reluctantly,
turned to Codex (for the first and only time in aoc 2026) with the
intention of using it as a sounding board and aid to understand the system
of equations that I intended to build (which for me would have involved
some learning). But, I first asked whether my earlier assumption on the
'is between' aliases had been justified (I'd come to doubt this and wanted
to clarify whether the simplified graph I was working with was justified).
Codex advised that the aliases were sound because 'is between' here means
exactly halfway between (the bold 'exactly halfway between' in the puzzle
instructions) - this was something I'd realised from the off (the very
reason why I'd realised they were aliases) but seem to have then reduced in
my mind to the idea of the middle node being merely equidistant to its
neighbours rather than exactly halfway between them (I should have taken
the time to re-familarize myself with the instructions at some point). Now,
in light of having seen the patterns in the graph, that 'exactly halfway
between' took on much more significance... I (not codex) realised that
there are plenty of parts in the graph that look like this:
A--D
|  |
B  E
|  |
C--F
B is between A and C
E is between D and F
A is +x, -y from D
F is -x, +y from C (or C is +x, -y from F)
i.e. the vector from A to D is the same as that from C to F. So, if B is
exactly halfway between A and C (not merely equidistant from both) and E
similarly exactly halfway bewteen D and F, then the the vector from B to E
must be the same as that from A to D! Finding E from B in this way
(`add_parallel_betweens`) provides for then finding further nodes with the
part 1 solution (`fill_what_can`) and it turns out that iterating over
these two process provides for getting out the whole graph (or at least
enough to reach 'X').

The solution here is reduced to the minimum (it does still require the
aliases to be cleared). (See `07_scratchpad.py` for all the avenues I'd
wandered down before getting here.)

This puzzle has, yet again, made clear the need to read the puzzles
properly (at least for the more complicated ones), to make sure that have
the constraints clear and to not lose sight of them (the 'exactly halfway
between' here was even in bold).

If looking for a simultaneous equations solution then I doubt there's one
much cleaner than this from hyperneutrino...
    https://github.com/hyperneutrino/advent-of-code/blob/main/2026/day-07/part-2.py

total: Too long.
16234 (day 18!)
#geometry  #graph
"""

import re
from collections import defaultdict

from aocd import get_data

raw = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

raw = get_data(day=7, year=2026)


def fill_what_can(
    lines, locs: dict[str, tuple[int, int]]
) -> dict[str, tuple[int, int]]:
    prev_len_locs = -1
    while len(locs) != prev_len_locs:
        prev_len_locs = len(locs)
        for line in lines:
            parts = line.split()
            if "is at" in line and parts[0] not in locs:
                locs[parts[0]] = tuple(map(int, parts[-1].split(",")))
            if "from" in line and parts[0] not in locs and parts[-1] in locs:
                a, b = tuple(map(int, parts[2].split(",")))
                locs[parts[0]] = (locs[parts[-1]][0] + a, locs[parts[-1]][1] + b)
            if "from" in line and parts[-1] not in locs and parts[0] in locs:
                a, b = tuple(map(int, parts[2].split(",")))
                locs[parts[-1]] = (locs[parts[0]][0] - a, locs[parts[0]][1] - b)
            if "is between" in line:  # D is between E and B
                if parts[0] not in locs and parts[-3] in locs and parts[-1] in locs:
                    dr = (locs[parts[-3]][0] - locs[parts[-1]][0]) // 2
                    dc = (locs[parts[-3]][1] - locs[parts[-1]][1]) // 2
                    locs[parts[0]] = (locs[parts[-1]][0] + dr, locs[parts[-1]][1] + dc)
                if parts[-3] not in locs and parts[0] in locs and parts[-1] in locs:
                    dr = locs[parts[0]][0] - locs[parts[-1]][0]
                    dc = locs[parts[0]][1] - locs[parts[-1]][1]
                    locs[parts[-3]] = (locs[parts[0]][0] + dr, locs[parts[0]][1] + dc)
                if parts[-1] not in locs and parts[0] in locs and parts[-3] in locs:
                    dr = locs[parts[0]][0] - locs[parts[-3]][0]
                    dc = locs[parts[0]][1] - locs[parts[-3]][1]
                    locs[parts[-1]] = (locs[parts[0]][0] + dr, locs[parts[0]][1] + dc)
    return locs


# part 1
LINES = raw.splitlines()
LOCS: dict[str, tuple[int, int]] = fill_what_can(LINES, {})
print(LOCS["SHOVEL"])

# part 2


def get_locs(line: str) -> list[str]:
    parts = line.split()
    if "is at" in line:
        return [parts[0]]
    if "from" in line:
        return [parts[0], parts[-1]]
    if "between" in line:
        return [parts[0], parts[-3], parts[-1]]
    assert False


def get_aliases(lines) -> dict[str : set[str]]:
    """Get location aliases."""
    locs_all = set([*get_locs(line) for line in lines])
    loc_to_lines = {loc: [l for l in lines if loc in get_locs(l)] for loc in locs_all}
    aliases = defaultdict(set)
    for vs in loc_to_lines.values():
        if len(vs) != 2:
            continue
        if all("is between" in v for v in vs):
            locs0 = get_locs(vs[0])
            locs1 = get_locs(vs[1])
            if len(set(locs0 + locs1)) > 4:
                continue
            if not (locs0[0] == locs1[0] or set(locs0[1:]) == set(locs1[1:])):
                continue
            #  'WGTJMW': ['WSK is between BMQDB and WGTJMW', 'SQNWBS is between BMQDB and WGTJMW'],
            a, b = {*locs0} ^ {*locs1}
            aliases[a].add(b)
            aliases[b].add(a)
        if all(" from " in v for v in vs):
            parts0 = vs[0].split()
            parts1 = vs[1].split()
            if parts0[1:] == parts1[1:]:
                # 'NMQPD': ['QTQD is +116,-252 from NMQPD', 'QSPD is +116,-252 from NMQPD'],
                aliases[parts0[0]].add(parts1[0])
                aliases[parts1[0]].add(parts0[0])
            elif parts0[:-1] == parts1[:-1]:
                # 'PRGSKF': ['PRGSKF is +112,+325 from RG', 'PRGSKF is +112,+325 from CRB']
                aliases[parts0[-1]].add(parts1[-1])
                aliases[parts1[-1]].add(parts0[-1])
    return aliases


def order_in_between(line: str) -> str:
    """If `line` is an 'in between' then order the 'between' locations."""
    if "is between" not in line:
        return line
    parts = line.split()
    if parts[-3] > parts[-1]:
        line = " ".join(parts[:3]) + " " + parts[-1] + " and " + parts[-3]
    return line


def clear_aliases(lines):
    """Clear aliases from lines. Also removes any resulting duplicate lines."""
    while aliases := get_aliases(lines):
        for n, n_aliases in aliases.items():
            for n_alias in list(n_aliases):
                aliases[n] |= aliases[n_alias]

        # get groups of locations which are all the same location
        alias_groups = {tuple(sorted(alias_set)) for alias_set in aliases.values()}
        for alias_group in alias_groups:
            keep, lose = alias_group[0], alias_group[1:]  # keep only one of each group
            for alias in lose:
                lines_new = []
                for line in lines:
                    if line.startswith(f"{alias} "):
                        line = line.replace(f"{alias} ", f"{keep} ")
                    elif line.endswith(f" {alias}"):
                        # don't use replace here so as not to confuse "AB" with "ABC"
                        line = line[: -len(alias)] + keep
                    line = line.replace(f" {alias} ", f" {keep} ")
                    lines_new.append(line)
                lines = lines_new

        # make sure 'WSK is between WGTJMW and BMQDB' reads the same as
        # 'WSK is between BMQDB and WGTJMW' in order to remove duplicates...
        lines = [order_in_between(l) for l in lines]
        new_lines = []
        for line in lines:
            if line not in new_lines:
                new_lines.append(line)

        lines = new_lines
    return lines


LINES = clear_aliases(raw.splitlines())
LOCS_ALL = {*get_locs(line) for line in LINES}
LOC_TO_LINES = {loc: [l for l in LINES if loc in get_locs(l)] for loc in LOCS_ALL}


def get_ints(s) -> list[int]:
    return list(map(int, re.findall(r"(?:(?<!\d)-)?\d+", s)))


# key 'from' node, value ('vec', 'to node')
VECS: dict[str, tuple(tuple(int, int), str)] = {}
for line in LINES:
    if "from" not in line:
        continue
    # 'JD is -22,-60 from DRVKCS',
    locs = get_locs(line)
    assert len(locs) == 2
    vs = get_ints(line)
    VECS[locs[-1]] = ((vs[0], vs[1]), locs[0])
    VECS[locs[0]] = ((-vs[0], -vs[1]), locs[-1])


def add_parallel_betweens(LOCS) -> dict[str, tuple[int, int]]:
    """Add location where a set of 'between' nodes is parallel to another."""
    for line in LINES:
        if "is between" not in line:
            continue
        mid, left, right = get_locs(line)
        if mid not in LOCS:
            continue
        vec_up, nxt_up = VECS.get(left, (None, None))
        vec_down, nxt_down = VECS.get(right, (None, None))
        if vec_up is None or vec_down is None or vec_up != vec_down:
            continue
        common_lines = set(LOC_TO_LINES[nxt_up]) & set(LOC_TO_LINES[nxt_down])
        if len(common_lines) != 1:
            continue
        line = common_lines.pop()
        locs = get_locs(line)
        if "is between" in line and set(locs[1:]) == set([nxt_up, nxt_down]):
            LOCS[locs[0]] = (LOCS[mid][0] + vec_up[0], LOCS[mid][1] + vec_up[1])
    return LOCS


LOCS: dict[str, tuple[int, int]] = fill_what_can(LINES, {})

prev_len = -1
while prev_len != len(LOCS):
    prev_len = len(LOCS)
    LOCS = add_parallel_betweens(LOCS)
    LOCS = fill_what_can(LINES, LOCS)

print(LOCS["X"])
