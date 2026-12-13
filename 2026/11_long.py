"""Day 11: Sprawling Warehouse

NOTE: solution uses `exec` on data received via `aocd.get_data`

NOTE: See `11.py` for slightly streamlined solution - this file includes
additional verifications.

part 1: 18mins
Bug - of course I got my < and > around the wrong way in the code (them
needing to be the opposite as in the instructions).

part 2: Many many hours.
Intially tried working the instructions in reverse, hit an 'if' rule and
it all started to look a bit complicated. Turned to running some numbers
with part 1 and throught that there was a pattern to be had in the output
of the item number (`v`) for successive location ID values (`n`). From this
point on I starting digging a hole and kept on digging until I got it out
(a long, long time later) with a terrible approach that takes under 30
minutes to execute (and doesn't work on the example). The only thing it's
got going for it is that it works.

If you were to take the output of every location id from the minimum
value that returns 2026 (`START`) to the maximum value that returns 2026
(`END-1`), then around 88.4% (in my data) of those values return 2026. The
output comprises long ranges of location ids that return 2026. These ranges
ranges' are intersperced by relatively short gaps of values that don't
return 2026 (at least that's what I think it looks like - it's certainly
true towards the left of the data). Incidentally, the first and last item
numbers of any gap are one or two values (19955 or 1768064 in my data) -
from left to right the item numbers of a gap increase by one (for each
subsequent location ID) until it hits a value at which the next item number
flips to a different value and from here it decreases by one until it
reaches that last value (i.e. either 19955 or 1768064 in my data). The next
item number is the first 2026 of the next range.

The solution here simply moves through the output by:
  - from the start of the first range (i.e. range of subsequent location
    IDs that return 2026), scan forwards until find the next gap. Do this
    by looking at the item number at increments of `gap` until find one
    that's not 2026. `gap` here is evaluated as a constant based on the
    shortest gap in my data (found by interrogation of the data) which is
    then tightened on finding any narrower gap (i.e. it becomes
    increasingly less assuming). It's not airtight - an increment of `gap`
    could jump an actual smaller gap. I validated that there aren't smalled
    gaps on a handful of cases, but there were no guarantees (until the
    answer came out).
  - from the identified point in the gap, use binary search to identify the
    end of the prior range and start of the next one.
  - add the length of the prior range to the running total.
  - repeat for each subsequent range.

This approach should NOT have taken me anywhere near as long to get out as
it did - I'd unwittingly left a bug in part 1 (> and < rather than >= and
<=) which hadn't mattered for part 1, but it did for part 2 - I never
realised I was looking at the wrong data until a long time later when I
reimplemented the instructions (as lambdas to speed it up) and suddenly
found myself looking at different output which made it all a lot simpler
(the erroneous data had other values than 2026 within the 'valid ranges').

If I manage to recover sufficient Christmas spirit I might have a go at
implementing this as I suspect was intended - working the instructions in
reverse...?

total: Many hours of stubbornly digging a hole.
7398
#binary-search
"""

import functools
import re
import sys
from itertools import pairwise

from aocd import get_data

raw = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

raw = get_data(day=11, year=2026)


INSTRS = raw.splitlines()

# part 1


def f(acc, instr):
    parts = instr.split()
    vals = list(map(int, re.findall(r"(?:(?<!\d)-)?\d+", instr)))
    if "if acc" in instr:
        if parts[-2] == "<" and acc >= vals[-1]:
            return acc
        if parts[-2] == ">" and acc <= vals[-1]:
            return acc
    if parts[2] == "acc":
        return acc + vals[0]
    return vals[0] - acc


print(functools.reduce(f, INSTRS, 2026))

# part 2

lambdas = []
for line in raw.splitlines():
    parts = line.split()
    vals = list(map(int, re.findall(r"(?:(?<!\d)-)?\d+", line)))  # get all signed ints
    s = "lambdas.append(lambda acc: "
    if parts[2] == "acc":
        s += f"acc + {vals[0]}"
    else:
        s += f"{vals[0]} - acc"
    if "if acc" in line:
        s += f" if acc {parts[-2]} {vals[1]} else acc"
    s += ")"
    exec(s)


def f(acc, f):
    return f(acc)


# print(functools.reduce(f, lambdas, 2026))  # part 1 with alternative implementation


def get_v_for_n(n) -> int:
    return functools.reduce(f, lambdas, n)


def get_diffs(n, i=4):
    """Get a number of diffs (`i`) from `n`."""
    vs = [get_v_for_n(n_) for n_ in range(n, n + i + 1)]
    return [b - a for a, b in pairwise(vs)]


def in_inter_range(n) -> bool:
    """Query if `n` is in an inter-range."""
    return not in_range(n)


def in_range(n) -> bool:
    """Query if `n` is in a range."""
    return get_v_for_n(n) == 2026


def search_fwd_for_next_gap(start: int, gap: int) -> int:
    """Search for n in next gap from `start` of prior range.

    Returns n in next gap and diff (-1 or 1) at n.
    """
    n = start
    while get_v_for_n(n) == 2026:
        n += gap
    return n


def get_end_prev_range(inter: int, gap: int) -> int:
    """Get first n value after previous range.

    `after` is a value in the inter-range that follows the previous range.
    """
    assert in_inter_range(inter)
    frm = inter
    while not in_range(frm):
        frm -= gap // 2

    def home_in(frm, to):
        if frm + 1 == to:
            assert in_range(frm) and not in_range(to)
            return to
        n = frm + (to - frm) // 2
        if in_range(n):
            frm = n
        else:
            to = n
        return home_in(frm, to)

    return home_in(frm, inter)


def get_start_nxt_range(inter: int, gap: int) -> int:
    """Get first n value of first range after `inter`."""
    assert in_inter_range(inter)
    to = inter
    while not in_range(to):
        to += gap // 2

    def home_in(frm, to):
        if frm + 1 == to:
            assert not in_range(frm) and in_range(to)
            return to
        n = frm + (to - frm) // 2
        if not in_range(n):
            frm = n
        else:
            to = n
        return home_in(frm, to)

    return home_in(inter, to)


def get_crest(frm, to):
    """Find the crest of an inter-range.

    `frm` and `to` are both n values in the inter-range on either side of
    the crest.
    """
    assert in_inter_range(frm) and in_inter_range(to)

    def home_in(frm, to):
        if frm + 1 == to:
            return frm, to
        n = frm + (to - frm) // 2
        diffs = get_diffs(n, 4)
        if set(diffs) == {-1}:
            to = n
        else:
            frm = n
        return home_in(frm, to)

    return home_in(frm, to)


def verify_and_get_gap(end, start) -> int:
    """Verify and return gap between `end` of prior range and `start` or next range."""
    end_asc, start_desc = get_crest(end, start - 1)
    len_asc = get_v_for_n(end_asc) - get_v_for_n(end) + 1
    len_desc = get_v_for_n(start_desc) - get_v_for_n(start - 1) + 1
    gap = len_asc + len_desc
    assert start_nxt - end == gap
    return gap


VALS = list(map(int, re.findall(r"(?:(?<!\d)-)?\d+", raw)))  # get all signed ints
MIN = min(VALS) + min(VALS)  # + rather than *2 to account for a negative min value
MAX = max(VALS) + max(VALS)

gap = 5000000
CONST = 3000000000  # this value makes an assumption which is later verified

# Get END, the end of the last range
# MAX*2 considered > that the highest value that can result give a value of 2026
v = get_v_for_n(MAX * 2)
n = MAX * 2 - v
# given pattern:
assert get_v_for_n(n) == 2026
END = get_end_prev_range(n + CONST, gap)
v_end = get_v_for_n(END)
# verify is the actual end
assert get_v_for_n(END + MAX) - v_end == MAX
# assert END == 60111099796624

# Get START, the start of the fist range
v = get_v_for_n(MIN * 2)
n = MIN * 2 + v
# given pattern:
assert get_v_for_n(n) == 2026
START = get_start_nxt_range(n - CONST, gap)
v_start = get_v_for_n(START - 1)
# verify is the actual start
assert get_v_for_n(START - 1 + MIN) - v_start == abs(MIN)
# assert START == -124710945951748

start = START
tot = 0
i = 0
while True:
    i += 1
    inter = search_fwd_for_next_gap(start, gap)
    end_prev = get_end_prev_range(inter, gap)

    tot += end_prev - start
    if end_prev == END:
        break

    if not i % 500:
        print(start, gap, get_v_for_n(end_prev), get_v_for_n(start - 1), tot, i)

    if not i % 1000:
        # check assumption that there's not a tighter gap
        inter1 = search_fwd_for_next_gap(start, gap // 50)
        end_prev1 = get_end_prev_range(inter1, gap // 50)
        assert end_prev == end_prev1

    start_nxt = get_start_nxt_range(inter, gap)
    # optional verification of nature of pattern...
    # gap_ = verify_and_get_gap(end_prev, start_nxt)
    gap_ = start_nxt - end_prev
    if gap_ < gap:
        print("NEW MIN GAP!!", gap_)
        gap = gap_

    start = start_nxt

print(tot)
