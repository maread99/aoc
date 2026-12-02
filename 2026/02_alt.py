"""Day 2: Fulminating Farmland

Alternative version using the modulo (as implemented by Python for negative
values).

#modulo  #counter
"""

from collections import Counter

from aocd import get_data

# prog = "roygbv"
prog = "vbgyor"
# prog = "vvvvvv"

# prog = get_data(day=2, year=2026)

def walk(prog) -> int:
    total = 0
    prev_pos = 0
    for c in prog:
        pos = "roygbv".find(c)
        step = (pos - prev_pos) % 6  # modulo to wrap if (pos - prev_pos) < 0.
        total += step or 6  # if pos == prev_pos then add 6
        prev_pos = pos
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
