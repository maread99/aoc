"""Day 8: Word Pass

part 1: 10mins

part 2: 2hr 13mins
Looked for patterns first. Pretty quickly came to the belief that there
wasn't a pattern to be had (although not 100% sure this is true).

Explanation of my approach included in the code comments.

There's probably better ways to do it, this is just what ocurred to me.
Takes less than 20 seconds to come out on my machine.

total: 2hr 23mins
5112
#loop
"""

from aocd import get_data

raw = """Seed: abcde
Password start: 60
Password length: 8
"""

# raw = get_data(day=8, year=2026)

lines = raw.splitlines()
seed = lines[0].split()[-1]
start = int(lines[1].split()[-1])
p_len = int(lines[2].split()[-1])

s = seed

# part 1
i = 0
while len(s) < start + p_len:
    s += s[i : i + i + 1][::-1]
    i += 1

print(s[start - 1 : start - 1 + p_len])


# part 2
start += 100000000000000

# from the example:
# Step 5:
# abcdeacbedccaed
#     ^^^^^      vvvvv
# abcdeacbedccaedebcae
#
# Step 11:
# abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd
#           ^^^^^^^^^^^                                       vvvvvvvvvvv
# abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc

# Defining the part above '^^^^^' as 'feed' and the 'vvvvv' as the suffix...
# with every step the distance bewteen the feed and the suffix lengthens.
# To evaluate the suffix as at a specific step only requires the string
# to have reached a length of `step * 2 - 1`.
# We don't need the string to have a length of > 100000000000000, we just
# need the last suffix when the string would have crossed this length
# (assuming the password doesn't overlap suffixes - it didn't).
# The number of steps to reach 100000000000000 can be evaluated from
# what Gauss worked out before he was 10 - that the sum of the first n
# integers evaluates as n(n+1)/2. (With every step the string grows by the
# length of the step, such that at any step 'n' the string's full length
# would be 1 + 2 + 3 ... + n). By trail and error I evaluated 14150000 as
# being a bit more than the number of steps required for the full string to
# have exceeeded a length of 100000000000000.
# So the length of the string that we need to evaluate the suffix on
# crossing postiion 100000000000000 is less than 14150000 * 2.
LIMIT = 14150000 * 2

s = seed
pos_start_suf = len(seed)
i = 0
found_s = False
while pos_start_suf < start:
    if not found_s:
        suf = s[i : i + i + 1][::-1]
        if len(s) < LIMIT:
            s += suf
        else:
            found_s = True
    i += 1
    pos_start_suf += i

i -= 1  # got back to the last step number
pos_start_suf -= i  # and the position, in the 'full string', that the suffix started at
suf = s[i : i + i + 1][::-1]  # evaluate the last suffix
pos = start - pos_start_suf  # index position along suffix where password starts
print(suf[pos : pos + p_len])
