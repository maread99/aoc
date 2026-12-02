"""Day 2: Fulminating Farmland

part 1: 23mins
Kept getting the waypoints `base` and the program mixed up for the
examples.

part 2: 23mins
Wasted time thinking it was the waypoints that needed rearranging.

total: 46mins
10340

#counter
"""

from collections import Counter

from aocd import get_data

# prog = "roygbv"
prog = "vbgyor"
# prog = "vvvvvv"

# prog = get_data(day=2, year=2026)

def walk(prog) -> int:
    way = "roygbv" * len(prog)

    total = 0
    for c in prog:
        step = way[1:].find(c) + 1
        total += step
        way = way[step:]
    return total

# part 1
print(walk(prog))

# part 2

# prog = "rybryb"
# prog = "vrvbvg"
prog = "groovyyoyo"
# prog = "roygbvroygbvroygbv"

count = Counter(prog)
new_prog = ""
# create new program placing instructions in order of 'more valuable first', so
# roygbvroygbvroygbv -> rvgyyyoooo
# roygbvroygbvroygbv -> rrrvvvbbbgggyyyooo
for c in reversed("oygbvr"):
    new_prog += count[c] * c
print(walk(new_prog))
