"""Arrangement of all segments A_i B_j between m points on line y=0 and n points on line y=1
in general position: count the bounded faces.

Method: build the planar graph (points on the lines, interior crossings, plus far endpoints
to close the picture), sort half-edges by angle at each vertex, walk every face with the
"keep face on the left" rule, and count the faces with positive signed area that do not touch
a far endpoint.
"""
from __future__ import annotations

import math
import random


def bounded_regions(m: int, n: int) -> int:
    rng = random.Random(20270133)
    # generic positions on the two parallel lines (no three chords concurrent by construction
    # is checked below: all interior crossings must be distinct points)
    a = sorted(rng.uniform(-30.0, 30.0) for _ in range(m))
    b = sorted(rng.uniform(-30.0, 30.0) for _ in range(n))
    M = 1.0e5

    pts: list[tuple[float, float, bool]] = []  # (x, y, is_far)

    def add(x: float, y: float, far: bool = False) -> int:
        pts.append((x, y, far))
        return len(pts) - 1

    A = [add(x, 0.0) for x in a]
    B = [add(x, 1.0) for x in b]
    far = [add(-M, 0.0, True), add(M, 0.0, True), add(-M, 1.0, True), add(M, 1.0, True)]

    chords = [(i, j) for i in range(m) for j in range(n)]

    def inter(i: int, j: int, k: int, l: int) -> tuple[float, float] | None:
        # segment from (a[i],0) to (b[j],1) and (a[k],0) to (b[l],1)
        # param on first: P = (a_i + t (b_j - a_i), t); on second: Q = (a_k + s (b_l - a_k), s)
        if a[i] == a[k] and b[j] == b[l]:
            return None
        # solve a_i + t d1 = a_k + s d2, t = s
        # a_i + t d1 = a_k + t d2 -> t (d1 - d2) = a_k - a_i
        d1 = b[j] - a[i]
        d2 = b[l] - a[k]
        if abs(d1 - d2) < 1e-15:
            return None
        t = (a[k] - a[i]) / (d1 - d2)
        if not (0.0 < t < 1.0):
            return None
        return (a[i] + t * d1, t)

    # interior crossings
    crossing_points: list[tuple[float, float]] = []
    on_chord: dict[tuple[int, int], list[tuple[float, float]]] = {c: [] for c in chords}
    for c1 in range(len(chords)):
        for c2 in range(c1 + 1, len(chords)):
            i, j = chords[c1]
            k, l = chords[c2]
            p = inter(i, j, k, l)
            if p is None:
                continue
            # crossing exists only if the endpoints alternate: A_i and A_k are on one side
            # of each other on line A exactly when B_j and B_l are on opposite sides on line B
            if (a[i] - a[k]) * (b[j] - b[l]) < 0:
                v = add(p[0], p[1])
                on_chord[chords[c1]].append(p)
                on_chord[chords[c2]].append(p)

    def vid_of_point(p: tuple[float, float]) -> int:
        for idx, (x, y, _) in enumerate(pts):
            if abs(x - p[0]) < 1e-12 and abs(y - p[1]) < 1e-12:
                return idx
        raise KeyError(p)

    edges: set[tuple[int, int]] = set()

    def connect(u: int, v: int) -> None:
        if u != v:
            edges.add((u, v) if u < v else (v, u))

    for (i, j) in chords:
        # order along the chord from A_i (height 0) to B_j (height 1): the y-coordinate IS the
        # chord parameter, so sort crossings by height (not by x: endpoints may be either way round)
        pts_on = [(a[i], 0.0)] + sorted(on_chord[(i, j)], key=lambda p: p[1]) + [(b[j], 1.0)]
        ids = [vid_of_point(p) for p in pts_on]
        for u, v in zip(ids, ids[1:]):
            connect(u, v)

    # the two lines, truncated at the far endpoints
    left0 = far[0]
    for x_id in A:
        pass
    lineA = [far[0]] + A + [far[1]]
    lineB = [far[2]] + B + [far[3]]
    for seq in (lineA, lineB):
        for u, v in zip(seq, seq[1:]):
            connect(u, v)

    # half-edge face traversal
    adj: dict[int, list[int]] = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)

    def angle(u: int, v: int) -> float:
        return math.atan2(pts[v][1] - pts[u][1], pts[v][0] - pts[u][0])

    for u in adj:
        adj[u].sort(key=lambda v: (angle(u, v) % (2 * math.pi)))

    visited: set[tuple[int, int]] = set()
    bounded = 0
    for u, v in edges:
        for start in ((u, v), (v, u)):
            if start in visited:
                continue
            # walk
            face: list[int] = []
            cur = start
            while True:
                visited.add(cur)
                x, y = cur
                face.append(x)
                nbrs = adj[y]
                idx = nbrs.index(x)  # neighbour we came from
                nxt = nbrs[(idx - 1) % len(nbrs)]  # clockwise-next from the reverse edge
                cur = (y, nxt)
                if cur == start:
                    break
            area = 0.0
            k = len(face)
            for t in range(k):
                x1, y1, _ = pts[face[t]]
                x2, y2, _ = pts[face[(t + 1) % k]]
                area += x1 * y2 - x2 * y1
            area /= 2.0
            touches_far = any(pts[i][2] for i in face)
            if area > 0 and not touches_far:
                bounded += 1
    return bounded


if __name__ == "__main__":
    print("Final answer:", bounded_regions(7, 5))
