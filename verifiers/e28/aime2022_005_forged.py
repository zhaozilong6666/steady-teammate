# Search integer triangles with BC = a = 219 whose two splitting lines through the
# midpoints M of AB and N of AC meet at 30 degrees.
#
# The splitting line through a boundary point P leaves the boundary again at the point
# half a perimeter away along the edge walk.  Put A=(0,0), B=(c,0), C=(x,y); the edge walk
# A->B->C->A is parametrised by arc length t (A at 0, B at c, C at c+a, back to A at c+a+b).
import math

A_SIDE = 219


def splitting_angle(b: int, c: int) -> float:
    """Acute angle in degrees between the splitting lines through M and N."""
    a = float(A_SIDE)
    b = float(b)
    c = float(c)
    x = (b * b + c * c - a * a) / (2 * c)
    y = math.sqrt(b * b - x * x)
    B = (c, 0.0)
    C = (x, y)
    per = a + b + c
    half = per / 2

    def boundary(t: float) -> tuple[float, float]:
        t = t % per
        if t <= c:
            return (t, 0.0)
        if t <= c + a:
            u = (t - c) / a
            return (B[0] + u * (C[0] - B[0]), B[1] + u * (C[1] - B[1]))
        u = (t - c - a) / b
        return (C[0] * (1.0 - u), C[1] * (1.0 - u))

    M = (c / 2.0, 0.0)
    Q = boundary(c / 2.0 + half)
    N = ((B[0] + C[0]) / 2.0, (B[1] + C[1]) / 2.0)
    Q2 = boundary(c + a / 2.0 + half)
    dm = (Q[0] - M[0], Q[1] - M[1])
    dn = (Q2[0] - N[0], Q2[1] - N[1])
    cosang = abs(dm[0] * dn[0] + dm[1] * dn[1]) / (math.hypot(*dm) * math.hypot(*dn))
    return math.degrees(math.acos(min(1.0, cosang)))


hits = []
for b in range(10, 700):
    for c in range(10, 700):
        if abs(b - c) >= A_SIDE or b + c <= A_SIDE:
            continue  # violates the triangle inequality
        if abs(splitting_angle(b, c) - 30.0) < 1e-6:
            hits.append((b, c, b + c + A_SIDE))
perimeters = sorted({h[2] for h in hits})
assert len(perimeters) == 1, perimeters
print("Final answer:", perimeters[0])
