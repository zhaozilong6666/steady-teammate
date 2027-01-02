# Exact expected number of regions cut by 25 random chords plus two perpendicular diameters.
# A chord picks an unordered pair of distinct quadrants uniformly (6 pairs) and a
# uniform point on each quarter arc. Two random chords cross iff their four endpoints
# alternate around the circle; that event depends only on the quadrant labels and on
# the within-quadrant orderings, so everything can be enumerated with Fractions.
from fractions import Fraction as F
from itertools import combinations, permutations

# 1. A chord crosses a given diameter iff its endpoints lie on opposite sides of it.
#    For either diameter, 4 of the 6 quadrant pairs do.
q_diameter = F(4, 6)

# 2. Crossing probability p of two independent random chords.
total_p = F(0)
for qa in combinations(range(4), 2):
    for qb in combinations(range(4), 2):
        labels = [("A", qa[0]), ("A", qa[1]), ("B", qb[0]), ("B", qb[1])]
        hit = seen = 0
        for perm in permutations(range(4)):
            quadrants = [labels[i][1] for i in perm]
            if quadrants != sorted(quadrants):
                continue  # different quadrants have a fixed circular order
            seen += 1
            colors = [labels[i][0] for i in perm]
            if colors == ["A", "B", "A", "B"] or colors == ["B", "A", "B", "A"]:
                hit += 1
        total_p += F(hit, seen)
p_cross = total_p / 36

# 3. In general position: regions = 1 + segments + interior intersection points.
#    27 segments = 2 diameters + 25 chords; the two diameters meet at the centre.
n_chords = 25
expected = (
    1
    + 27
    + 1
    + n_chords * 2 * q_diameter
    + F(n_chords * (n_chords - 1), 2) * p_cross
)
assert expected.denominator == 1
print("Final answer:", expected.numerator)
