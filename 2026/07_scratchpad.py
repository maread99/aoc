"""Day 7: Lava Flows

A scratchpad of avenues I tired on the way to the solution in `07.py`.
"""

import itertools
import re
import sys
from collections import Counter, defaultdict
from pprint import pprint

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

def get_locs(line: str) -> list[str]:
    words = line.split()
    if "is at" in line:
        return [words[0]]
    elif "from" in line:
        return [words[0], words[-1]]
    elif "between" in line:
        return [words[0], words[-3], words[-1]]
    assert False


def get_aliases(lines):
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
            # NOTE: assumption that all these are reasonable to consider as
            # aliases may not be valid. Post Note - it is valid as 'is between'
            # translates as 'exactly halfway between'.
            #  'WGTJMW': ['WSK is between BMQDB and WGTJMW',
            #     'SQNWBS is between BMQDB and WGTJMW'],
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
    while aliases := get_aliases(lines):
        for k, k_aliases in aliases.items():
            for k_alias in list(k_aliases):
                aliases[k] |= aliases[k_alias]

        alias_groups = set([tuple(sorted(list(alias_set))) for alias_set in aliases.values()])
        for alias_group in alias_groups:
            keep, lose = alias_group[0], alias_group[1:]
            for alias in lose:
                lines_new = []
                for line in lines:
                    if line.startswith(f"{alias} "):
                        line = line.replace(f"{alias} ", f"{keep} ")
                    elif line.endswith(f" {alias}"):
                        # don't use replace here so as not to confuse "AB" with "ABC"
                        line = line[:-len(alias)] + keep
                    line = line.replace(f" {alias} ", f" {keep} ")
                    lines_new.append(line)
                lines = lines_new

        lines = [order_in_between(l) for l in lines]
        new_lines = []
        for line in lines:
            if line not in new_lines:
                new_lines.append(line)

        lines = new_lines
    return lines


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

lines = clear_aliases(raw.splitlines())
LOCS: dict[str, tuple[int, int]] = fill_what_can(lines, {})
print(LOCS["SHOVEL"], sep="")

# part 2

def clean(lines: list[str], prnt=False) -> list[str]:
    """Remove dead ends."""
    len_lines_prev = -1
    while len_lines_prev != len(lines):
        len_lines_prev = len(lines)
        locs_all = [*get_locs(line) for line in lines]
        count = Counter(locs_all)
        # locs that only appear in one instruction
        ones = [k for k, v in count.items() if v == 1]
        lines = [
            l
            for l in lines
            if "is at" in l
            or not any(loc in ones for loc in get_locs(l))
            # or "SHOVEL" in get_locs(l)  # TODO - in or out?
            or "X" in get_locs(l)
        ]
    return lines

def get_ints(s) -> list[int]:
    return list(map(int, re.findall(r"(?:(?<!\d)-)?\d+", s)))

# add parallel betweens
def add_parallel_betweens(lines, LOCS):
    for line in lines:
        if "is between" not in line:
            continue
        mid, left, right = get_locs(line)
        if mid not in LOCS:
            continue
        vec_up, nxt_up = VECS.get(left, (None, None))
        vec_down, nxt_down = VECS.get(right, (None, None))
        if vec_up is None or vec_down is None or vec_up != vec_down:
            continue
        common_lines = set(loc_to_lines[nxt_up]) & set(loc_to_lines[nxt_down])
        if len(common_lines) != 1:
            continue
        line = common_lines.pop()
        locs = get_locs(line)
        if "is between" in line and set(locs[1:]) == set([nxt_up, nxt_down]):
            LOCS[locs[0]] = (LOCS[mid][0] + vec_up[0], LOCS[mid][1] + vec_up[1])
    return LOCS

# key 'from' node, value ('vec', 'to node')
VECS: dict[str, tuple(tuple(int, int), str)] = {}
for line in lines:
    if "from" not in line:
        continue
    # 'JD is -22,-60 from DRVKCS',
    locs = get_locs(line)
    assert len(locs) == 2
    vs = get_ints(line)
    VECS[locs[-1]] = ((vs[0], vs[1]), locs[0])
    VECS[locs[0]] = ((-vs[0], -vs[1]), locs[-1])

LOCS_ALL = set([*get_locs(line) for line in lines])
loc_to_lines = {loc: [l for l in lines if loc in get_locs(l)] for loc in LOCS_ALL}


# lines = clean(lines)
LOCS: dict[str, tuple[int, int]] = fill_what_can(lines, {})
# lines = clear_aliases(lines)

prev_len = -1
while prev_len != len(LOCS):
    prev_len = len(LOCS)
    LOCS = add_parallel_betweens(lines, LOCS)
    LOCS = fill_what_can(lines, LOCS)

print(LOCS["X"])

sys.exit()

# 19764,17662

# prev_len = -1
# while prev_len != len(LOCS):
#     prev_len = len(LOCS)
#     print(f"{prev_len=}")
#     LOCS = fill_equivalences(LOCS, lines)
#     LOCS = fill_what_can(lines, LOCS)
#     print(f"{len(LOCS)=}")

# pprint(locs)

# print(len(LOCS))
# print(LOCS["X"])
# sys.exit()

# find an inner subgraph from X out to known points, such that everything
# 'outside' of those known points can be ignored...

stack = ["X"]
seen = set()
while stack:
    loc = stack.pop()
    if loc in seen:
        continue
    seen.add(loc)
    if loc in LOCS:
        continue
    lines = loc_to_lines[loc]
    for line in lines:
        locs = get_locs(line)
        other_locs = set(locs) - {loc}
        if "is at" in line:
            # NOTE: should be reduntdant given tha first looking if any loc in LOCS
            assert False
        for other_loc in other_locs:
            stack.append(other_loc)

print(f"{len(seen)=}")
print(f"{len(LOCS)=}")
print(f"{len(LOCS_ALL)=}")

sys.exit()


# explore which lines / locs have been resolved / untouched / partially resolved
lines_cross = []
lines_only_before_shovel = []
lines_only_x_side = []

locs_in_a_cross_line = set()
locs_in_fully_resolved_lines = set()
locs_in_fully_unresolved_lines = set()

LOCS_INITIAL = set(LOCS)

for line in lines:
    locs = set(get_locs(line))
    assert locs
    if locs.isdisjoint(LOCS_INITIAL):
        lines_only_x_side.append(line)
        locs_in_fully_unresolved_lines |= locs
    elif locs <= LOCS_INITIAL:
        assert not locs.isdisjoint(LOCS_INITIAL)
        lines_only_before_shovel.append(line)
        locs_in_fully_resolved_lines |= locs
    else:
        new_locs = locs - LOCS_INITIAL
        n_new_locs = len(new_locs)
        # if 0 then would have been subset, if len(locs) then would have been disjoint
        assert n_new_locs > 0 and n_new_locs < len(locs), (locs, new_locs)
        # len(locs - LOCS_TO_SHOVEL) > 0 and len(locs - LOCS_TO_SHOVEL) < len(locs):
        lines_cross.append(line)
        locs_in_a_cross_line |= locs


LOCS_ALL = set([*get_locs(line) for line in lines])
loc_to_lines = {loc: [l for l in lines if loc in get_locs(l)] for loc in LOCS_ALL}

# for line in lines_cross:
#     # print(line)
#     locs = get_locs(line)
#     print(sum(loc in LOCS for loc in locs))



print(f"{len(LOCS)=}")
print(f"{len(LOCS_ALL)=}")
print(f"{len(locs_in_fully_resolved_lines)=}")
print(f"{len(locs_in_a_cross_line)=}")
print(f"{len(locs_in_fully_unresolved_lines)=}")

# print(f"{len(locs_only_before_shovel - locs_cross)=}")
# print(f"{len(locs_only_before_shovel - locs_only_x_side)=}")

print(f"\n{len(locs_in_a_cross_line - locs_in_fully_resolved_lines - locs_in_fully_unresolved_lines)=}")
print(f"{len(locs_in_a_cross_line - locs_in_fully_resolved_lines)=}")
print(f"{len(locs_in_a_cross_line - locs_in_fully_unresolved_lines)=}")
print(f"{len(locs_in_a_cross_line & locs_in_fully_resolved_lines)=}")
print(f"{len(locs_in_a_cross_line & locs_in_fully_unresolved_lines)=}")
# print(f"{len(locs_only_x_side - locs_cross)=}")
# print(f"{len(locs_only_x_side - locs_only_before_shovel)=}")


print(f"\n{len(lines)=}")
print(f"{len(lines_only_before_shovel)=}")
print(f"{len(lines_cross)=}")
print(f"{len(lines_only_x_side)=}")


locs_look_at = locs_in_a_cross_line - locs_in_fully_resolved_lines - locs_in_fully_unresolved_lines  # LOCS_ALL
loc_to_lines = {loc: [l for l in lines if loc in get_locs(l)] for loc in locs_look_at}
# LOOK AT WHAT THE UNRESOLVED ONES LOOK LIKE...
# for k, v in loc_to_lines.items():
#     if k in locs_in_a_cross_line:
#         print(k, v)

# pprint(lines_cross)
# pprint(sorted(lines_only_x_side))

# pprint(loc_to_lines)

sys.exit()

# interrogation helpers...

# print loc lines between a node and a target node...
def loc_lines_for_path(n, target, seen=set(), seen_lines=[]):
    lines = loc_to_lines[n]
    for line in lines:
        if line not in seen_lines:
            print(n, ":", line)
            seen_lines.add(line)
    seen.add(n)
    if n == target:
        return
    for line in lines:
        locs = set(get_locs(line)) - {n}
        for loc in locs:
            if loc in seen:
                continue
            loc_lines_for_path(loc, target, seen, seen_lines)


print(loc_to_lines["X"])
locs_ = ["X", "SPG", "GPFN", "WNCK", "JN"]
for loc_ in locs_:
    print(loc_, loc_to_lines[loc_])
    print(f"{loc_ in LOCS=}")

line = lines_cross[0]
locs = get_locs(line)
cross_loc = [loc for loc in locs if loc in LOCS]
print(f"{cross_loc=}")
out = [loc for loc in locs if loc not in LOCS]
for loc in out:
    print(loc, loc_to_lines[loc])
locs_ = ["TVMRV", "FPHF", "HR", "VQSWT", "TJBKVN", "KGQ"]
for loc_ in locs_:
    print(loc_, loc_to_lines[loc_])
    print(f"{loc_ in LOCS=}")


## PREV, GRAPHING BACK FROM X TO KNOWN...

stack = [["X"]]
PATHS = []
seen = []
while stack:
    path = stack.pop()
    if path in seen:
        continue
    seen.append(path)
    loc = path[-1]
    if loc in LOCS:
        PATHS.append(path)
        continue
    lines = loc_to_lines[loc]
    for line in lines:
        locs = get_locs(line)
        other_locs = set(locs) - {loc}
        # for loc_ in other_locs.copy():
        #     if loc_ in LOCS:
                
        #         PATHS.append(path + [loc_])
        #         other_locs -= {loc_}
        if "is at" in line:
            # NOTE: should be reduntdant given tha first looking if any loc in LOCS
            assert False
            path.append(other_locs.pop())
            print("EXITING SECOND EXIT")
            print(path)
            sys.exit()  # TODO: TEMP, just one, or are there more?
        if "from" in line:
            assert len(other_locs) == 1
            other_loc = other_locs.pop()
            if other_loc not in path:
                stack.append(path + [other_loc])
        if "between" in line:
            # assert len(other_locs) == 2, (line, loc, other_locs)
            # S is between DRPRGT and DN
            if locs[0] == loc:
                for other_loc in other_locs:
                    if other_loc not in path:
                        stack.append(path + [other_loc])
            else:
                other_loc = locs[0]
                if other_loc not in path:
                    stack.append(path + [other_loc])

print(f"{len(PATHS)}")
# pprint(PATHS)

# for path in PATHS:
#     assert not any(loc in LOCS for loc in path[:-1])
#     assert path[-1] in LOCS
#     print(path, "\n\n\n\n")

PATHS.sort(key=lambda p: len(p))
print(PATHS[-1])
for loc_ in PATHS[-1]:
    print("\n", loc_, loc_to_lines[loc_])

# print(Counter(tuple(l) for l in PATHS).values())

sys.exit()

## OLD OLD OLD OLD OLD RETAINED FOR REFERENCE

# looks like EQUI DISTANT PATHS not a thing, so back to wondering where to next...
for line in lines:
    if "between" not in line:
        continue
    # 'WHHFR is between GG and KJNFWC'  # GG in known
    locs = get_locs(line)
    left, right = locs[-2], locs[-1]
    loc_mid = locs[0]
    loc_lines = loc_to_lines[left]
    # print("\n", line)
    for loc_line in loc_lines:
        # if loc_line != line:
            # print(f"left {loc_line=}")
        # 'QJK is between FPQJSC and WHHFR'  # FPQJSC in known
        locs_ = get_locs(loc_line)
        if locs_[0] == left and loc_mid in locs_[1:]:
            print(f"{line}")
            print(f"{loc_line}")
    loc_lines = loc_to_lines[right]
    for loc_line in loc_lines:
        # if loc_line != line:
            # print(f"right {loc_line=}")
        locs_ = get_locs(loc_line)
        if locs_[0] == right and loc_mid in locs_[1:]:
            print(f"{line}")
            print(f"{loc_line}")


def fill_equivalences(locs, lines):
    locs_all = set([*get_locs(line) for line in lines])
    loc_to_lines = {loc: [l for l in lines if loc in get_locs(l)] for loc in locs_all}
    for vs in loc_to_lines.values():
        assert len(vs) <= 2
        if len(vs) == 1:
            continue
        if not all("is between" in v for v in vs):
            continue
        locs0 = get_locs(vs[0])
        locs1 = get_locs(vs[1])
        if len(set(locs0 + locs1)) > 4:
            continue
        if not (locs0[0] == locs1[0] or set(locs0[1:]) == set(locs1[1:])):
            continue
        a, b = {*locs0} ^ {*locs1}
        if a in locs and b not in locs:
            locs[b] = locs[a]
        if b in locs and a not in locs:
            locs[a] = locs[b]
    return locs



# print([tuple((set(get_locs(inst)) & LOCS_SET)) for inst in cross])
# print(set([tuple(set(get_locs(inst)) & LOCS_SET) for inst in cross]))
count = Counter([tuple((set(get_locs(inst)) & LOCS_INITIAL)) for inst in lines_cross])
print(f"{count.most_common(3)=}")
print()



# remove all dead ends
def clean(insts: list[str], prnt=False) -> list[str]:
    """Remove dead ends"""
    all_locs = []
    for line in insts:
        locs = get_locs(line)
        all_locs.extend(locs)

    # TODO: this could be more effective, surely?
    count = Counter(all_locs)
    print(f"{len(count)}")
    # all locs that only appear in one instruction
    ones = [k for k, v in count.items() if v == 1]
    if prnt:
        print(ones)
    remove = []
    for k in ones:
        for inst in insts:
            if k in get_locs(inst) and "X" not in get_locs(inst):
                remove.append(inst)
                # print()
                # print(k)
                # print(inst)
    for r in remove:
        try:
            insts.remove(r)
        except ValueError:
            continue
    return insts


i = 0
while True:
    # print(f"clean num: {i}")
    len_prev = len(insts)
    nxt_insts = clean(insts)
    if len(nxt_insts) == len_prev:
        break
    insts = nxt_insts
    i += 1


LOCS: dict[str, tuple[int, int]] = {}  # TODO: LOSE..."X": (0, 0)}
TARGET = "X"

print(f"before locs: {len(insts)=}")

remove = []
prev_len = 0
for i, line in enumerate(itertools.cycle(insts)):
    if len(LOCS) and not i % len(insts):
        new_len = len(LOCS)
        if new_len == prev_len:
            # print(f"{i=}")
            break
        prev_len = new_len
    # print(f"{len(LOCS)=}")
    if TARGET in LOCS:
        break
    words = line.split()
    # print(f"{line=}")
    # print(f"{words=}")
    # print(f"{"from" in line=}")
    if "is at" in line and words[0] not in LOCS:
        LOCS[words[0]] = tuple(map(int, words[-1].split(",")))
        remove.append(line)
    if "from" in line and words[0] not in LOCS and words[-1] in LOCS:
        a, b = tuple(map(int, words[2].split(",")))
        LOCS[words[0]] = (LOCS[words[-1]][0] + a, LOCS[words[-1]][1] + b)
        remove.append(line)
    if "from" in line and words[-1] not in LOCS and words[0] in LOCS:
        a, b = tuple(map(int, words[2].split(",")))
        LOCS[words[-1]] = (LOCS[words[0]][0] - a, LOCS[words[0]][1] - b)
        remove.append(line)
    if "is between" in line and words[0] not in LOCS:
        if words[-3] in LOCS and words[-1] in LOCS:
            # print("IN ONE")
            LOCS[words[0]] = (
                LOCS[words[-1]][0] + ((LOCS[words[-3]][0] - LOCS[words[-1]][0]) // 2),
                LOCS[words[-1]][1] + ((LOCS[words[-3]][1] - LOCS[words[-1]][1]) // 2),
            )
            remove.append(line)
    # D is between E and B
    if "is between" in line and words[-3] not in LOCS:
        if words[0] in LOCS and words[-1] in LOCS:
            # print("IN TWO")
            dr = LOCS[words[0]][0] - LOCS[words[-1]][0]
            dc = LOCS[words[0]][1] - LOCS[words[-1]][1]
            LOCS[words[-3]] = (LOCS[words[0]][0] + dr, LOCS[words[0]][1] + dc)
            remove.append(line)
    if "is between" in line and words[-1] not in LOCS:
        if words[0] in LOCS and words[-3] in LOCS:
            # print("IN THREE")
            dr = LOCS[words[0]][0] - LOCS[words[-3]][0]
            dc = LOCS[words[0]][1] - LOCS[words[-3]][1]
            LOCS[words[-1]] = (LOCS[words[0]][0] + dr, LOCS[words[0]][1] + dc)
            remove.append(line)
    # TODO-note: was it the in betweens?

print(f"{len(remove)=}")
print(f"{len(insts)=}")

# for r in remove:
#     insts.remove(r)


def eval_locs(insts: list[str], LOCS: dict | None = None) -> dict[int, tuple[int, int]]:
    LOCS = LOCS if LOCS else {}
    prev_len = 0
    for i, line in enumerate(itertools.cycle(insts)):
        if len(LOCS) and not i % len(insts):
            new_len = len(LOCS)
            if new_len == prev_len:
                # print(f"{i=}")
                break
            prev_len = new_len
        # print(f"{len(LOCS)=}")
        if TARGET in LOCS:
            break
        words = line.split()
        # print(f"{line=}")
        # print(f"{words=}")
        # print(f"{"from" in line=}")
        if "is at" in line and words[0] not in LOCS:
            LOCS[words[0]] = tuple(map(int, words[-1].split(",")))
        if "from" in line and words[0] not in LOCS and words[-1] in LOCS:
            a, b = tuple(map(int, words[2].split(",")))
            LOCS[words[0]] = (LOCS[words[-1]][0] + a, LOCS[words[-1]][1] + b)
        if "from" in line and words[-1] not in LOCS and words[0] in LOCS:
            a, b = tuple(map(int, words[2].split(",")))
            LOCS[words[-1]] = (LOCS[words[0]][0] - a, LOCS[words[0]][1] - b)
        if "is between" in line and words[0] not in LOCS:
            if words[-3] in LOCS and words[-1] in LOCS:
                # print("IN ONE")
                LOCS[words[0]] = (
                    LOCS[words[-1]][0]
                    + ((LOCS[words[-3]][0] - LOCS[words[-1]][0]) // 2),
                    LOCS[words[-1]][1]
                    + ((LOCS[words[-3]][1] - LOCS[words[-1]][1]) // 2),
                )
        # D is between E and B
        if "is between" in line and words[-3] not in LOCS:
            if words[0] in LOCS and words[-1] in LOCS:
                # print("IN TWO")
                dr = LOCS[words[0]][0] - LOCS[words[-1]][0]
                dc = LOCS[words[0]][1] - LOCS[words[-1]][1]
                LOCS[words[-3]] = (LOCS[words[0]][0] + dr, LOCS[words[0]][1] + dc)
        if "is between" in line and words[-1] not in LOCS:
            if words[0] in LOCS and words[-3] in LOCS:
                # print("IN THREE")
                dr = LOCS[words[0]][0] - LOCS[words[-3]][0]
                dc = LOCS[words[0]][1] - LOCS[words[-3]][1]
                LOCS[words[-1]] = (LOCS[words[0]][0] + dr, LOCS[words[0]][1] + dc)
    return LOCS


# ALL_LOCS = set()
# for line in insts:
#     locs = get_locs(line)
#     ALL_LOCS |= set(locs)
# print(f"{len(ALL_LOCS)=}")

for inst in insts.copy():
    locs = get_locs(inst)
    for loc in locs:
        rtrn = eval_locs(insts, {loc: (0, 0)})
        if len(rtrn) > 200:
            print(len(rtrn))

# print(f"{len(insts)=}")
# print(LOCS)
# print(f"{len(LOCS)=}")

# sys.exit()


LOCS["KPWDS"] = (0, 0)

print(f"{len(LOCS)=}")

# print(f"{len(insts)=}")
# pprint(insts)
# print("GPFN" in LOCS)
# print("SPG" in LOCS)

# LOCS_SET = set(LOCS)

# workable_insts = []

# workable_locs = []
# for inst in insts:
#     locs = get_locs(inst)
#     if len(set(locs) & LOCS_SET) > 0:
#         workable_insts.append(inst)
#         workable_locs.extend(locs)

# pprint(workable_insts)

# count = Counter(workable_locs)
# print(f"{count=}")
# print(f"{count.most_common(5)=}")
# 'BTVCB', 2), ('JM', 2), ('CT', 2)


# print("\n", "BTVCB", sep="")
# for inst in insts:
#     if "BTVCB" in get_locs(inst):
#         knowns = [loc for loc in get_locs(inst) if loc in LOCS]
#         print(inst, knowns)

# print("\n", "JM", sep="")
# for inst in insts:
#     if "JM" in get_locs(inst):
#         knowns = [loc for loc in get_locs(inst) if loc in LOCS]
#         print(inst, knowns)

# print("\n", "CT", sep="")
# for inst in insts:
#     if "CT" in get_locs(inst):
#         knowns = [loc for loc in get_locs(inst) if loc in LOCS]
#         print(inst, knowns)


# for loc, _ in count.most_common(5):
#     print(loc, f"{loc in LOCS=}")

# print()
# pprint(workable_insts)
# print(f"{len(workable_insts)=}")
# print(f"{len(workable_locs)=}")
# print(f"{len(workable_locs) - len(workable_insts)=}")

# print(LOCS)
# print(insts)

# loc = "FTBM"
# print(loc)
# for inst in insts:
#     if loc in inst:
#         print(inst)


# print()
# for inst in insts:
#     if "NWFSNP" in inst:
#         print(inst)

# print(f"{len(cross) + len(before_shovel) + len(x_side_only)=}")
# print(f"{len(cross)=}")
# print(f"{len(only_before_shovel)=}")
# print(f"{len(only_x_side)=}")
# print(f"{len(insts)=}")

# pprint(only_x_side)
# print(f"{sum("is at" in inst for inst in only_x_side)=}")

# assert  == len(insts)

# if LOCS ALL_LOCS


# a, b =  zip(*LOCS.values())
# print(f"{min(a)=}")
# print(f"{max(a)=}")
# print(f"{min(b)=}")
# print(f"{max(b)=}")

# min(a)=15012
# max(a)=21974
# min(b)=16024
# max(b)=20726

# POSSIBILITY?
# (20010, 17126)  based on last one to resolve
