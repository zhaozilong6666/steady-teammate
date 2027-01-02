# Count collections of 16 distinct subsets of {1,2,3,4,5} such that any two members
# of the collection intersect.
#
# Complementary pairs: a pairwise-intersecting family contains at most one set from each
# pair {S, complement(S)}.  There are 16 such pairs among the 32 subsets, so a family of
# 16 sets must pick exactly one set from every pair.  Enumerate all 2^16 selections and
# test the intersection of the whole family with bitmasks (bit i = element i+1).

FULL = 31
pairs = [(s, FULL ^ s) for s in range(16)]

count = 0
for choice in range(1 << 16):
    family = [pairs[i][(choice >> i) & 1] for i in range(16)]
    common = FULL
    for a in family:
        common &= a
    if common:
        count += 1

print("Final answer:", count)
