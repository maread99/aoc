"""Day 1: Dusty Shed

part 1: 5mins
part 2: 2mins

Grateful for an easy one to start off with in these post 'I no longer code'
days. (Managed to take three minutes to realise the first arg to `map`
takes the type, not the second.)

total: 7mins
~9500
#counter
"""

from collections import Counter

from aocd import get_data

raw = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

# raw = get_data(day=1, year=2026)

nums = list(map(int, raw.splitlines()))
counts = Counter(nums).most_common()

# part 1
total = 1
for v, _count in counts[:3]:
    total *= v
print(total)

# part 2
total = 1
for v, _count in counts[-3:]:
    total *= v
print(total)

# Alternative
# import math
# print(math.prod(v for v, _count in counts[:3]))
# print(math.prod(v for v, _count in counts[-3:]))

# Alternative
# liked this use of unpacking from https://github.com/iKevinY/advent/blob/main/2026/day01.py
# a, b, c, *_, x, y, z = [v for v, _count in counts]
# print(a * b * c)
# print(x * y * z)
