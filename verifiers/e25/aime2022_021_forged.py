# Locate the configuration described in the problem and compute the area of the
# hexagon A-B-O1-C-D-O2 with the shoelace formula.
#
# Coordinates: O1 = (0, 0), O2 = (15, 0); omega1 has radius r1, omega2 radius r2 = 15 - r1.
# The third circle Omega passes through O1 and O2, so its centre is (7.5, k) and its
# squared radius is 7.5**2 + k**2.  The common chord of omega1 and Omega (points B, C)
# lies on the radical axis  15x + 2ky = r1**2, and the common chord of omega2 and Omega
# (points A, D) lies on  15x - 2ky = 225 - r2**2.  We solve  AB = 2,  CD = 16  for
# (r1, k) with Newton's method, starting from the best point of a coarse grid.
import math

O1 = (0.0, 0.0)
O2 = (15.0, 0.0)
TARGET_AB = 2.0
TARGET_CD = 16.0
DIST_O1O2 = 15.0


def circle_line(cx, cy, r, nx, ny, c):
    """Two intersection points of circle (cx, cy, r) with line nx*x + ny*y = c."""
    d = nx * cx + ny * cy - c
    n2 = nx * nx + ny * ny
    fx, fy = cx - nx * d / n2, cy - ny * d / n2
    h2 = r * r - d * d / n2
    if h2 <= 0.0:
        return None
    h = math.sqrt(h2)
    s = math.sqrt(n2)
    return ((fx - ny * h / s, fy + nx * h / s), (fx + ny * h / s, fy - nx * h / s))


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def is_convex(poly):
    turns = [turn(poly[i], poly[(i + 1) % len(poly)], poly[(i + 2) % len(poly)]) for i in range(len(poly))]
    return all(t > 0 for t in turns) or all(t < 0 for t in turns)


def hexagon_area(poly):
    twice = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                for i in range(len(poly)))
    return abs(twice) / 2.0


def evaluate(r1, k):
    """Return (AB - 2, CD - 16, hexagon) for the unique convex labelling, else None."""
    r2 = DIST_O1O2 - r1
    p1 = circle_line(0.0, 0.0, r1, 15.0, 2.0 * k, r1 * r1)
    p2 = circle_line(15.0, 0.0, r2, 15.0, 2.0 * k, 225.0 - r2 * r2)
    if p1 is None or p2 is None:
        return None
    for B, C in (p1, p1[::-1]):
        for A, D in (p2, p2[::-1]):
            poly = [A, B, O1, C, D, O2]
            if is_convex(poly):
                return dist(A, B) - TARGET_AB, dist(C, D) - TARGET_CD, poly
    return None


# coarse grid for a starting point
best = None
for i in range(1, 60):
    r1 = i * 0.25
    for j in range(-40, 41):
        k = j * 0.25
        ev = evaluate(r1, k)
        if ev is None:
            continue
        score = abs(ev[0]) + abs(ev[1])
        if best is None or score < best[0]:
            best = (score, r1, k)
_, r1, k = best

# Newton on F(r1, k) = (AB - 2, CD - 16)
for _ in range(40):
    f1, f2, poly = evaluate(r1, k)
    h = 1e-6
    g1, g2, _ = evaluate(r1 + h, k)
    q1, q2, _ = evaluate(r1, k + h)
    j11, j21 = (g1 - f1) / h, (g2 - f2) / h
    j12, j22 = (q1 - f1) / h, (q2 - f2) / h
    det = j11 * j22 - j12 * j21
    dr = (f1 * j22 - j12 * f2) / det
    dk = (j11 * f2 - f1 * j21) / det
    r1 -= dr
    k -= dk
    if abs(dr) + abs(dk) < 1e-13:
        break

res_ab, res_cd, poly = evaluate(r1, k)
assert abs(res_ab) < 1e-9 and abs(res_cd) < 1e-9
area = hexagon_area(poly)
print("Final answer:", int(round(area)))
