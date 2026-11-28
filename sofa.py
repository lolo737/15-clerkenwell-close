"""Plan-view sofa test for a U-shaped (two-flight, half-landing) stair.

A rectangle (sofa) must travel from the bottom of flight 1, across the half
landing, to the bottom of flight 2 (180 degree turn). Flights are W wide,
separated by a well wall of thickness g. Landing depth D (along the flights).
Config space (x, y, theta) is searched breadth-first on a grid.
Conservative: sofa kept level in plan; real carrying tilts it along the slope.
"""
import sys, math
from collections import deque
from shapely.geometry import box, Polygon
from shapely.affinity import rotate, translate
from shapely.prepared import prep

def free_space(W, g, D, run=4.0):
    f1 = box(0, -run, W, D)
    f2 = box(W + g, -run, 2 * W + g, D)
    landing = box(0, 0, 2 * W + g, D)
    return prep(f1.union(f2).union(landing))

def solvable(W, g, D, L=2.5, w=0.95, step=0.05, dth=5):
    free = free_space(W, g, D)
    thetas = list(range(0, 180, dth))
    xs = [i * step for i in range(int((2 * W + g) / step) + 1)]
    ys = [-3.5 + i * step for i in range(int((3.5 + D) / step) + 1)]
    base = box(-L / 2, -w / 2, L / 2, w / 2)
    cache = {}
    def ok(ix, iy, it):
        k = (ix, iy, it)
        if k in cache: return cache[k]
        p = translate(rotate(base, thetas[it], origin=(0, 0)), xs[ix], ys[iy])
        cache[k] = free.contains(p)
        return cache[k]
    # start: centre in flight 1, well below landing, long axis along travel (90 deg)
    it90 = thetas.index(90)
    sx = min(range(len(xs)), key=lambda i: abs(xs[i] - W / 2))
    sy = min(range(len(ys)), key=lambda i: abs(ys[i] + 2.5))
    gx = min(range(len(xs)), key=lambda i: abs(xs[i] - (1.5 * W + g)))
    if not ok(sx, sy, it90): return False
    seen = {(sx, sy, it90)}
    q = deque([(sx, sy, it90)])
    while q:
        ix, iy, it = q.popleft()
        if ix == gx and iy == sy and it == it90: return True
        for dx, dy, dt in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            nx, ny, nt = ix + dx, iy + dy, (it + dt) % len(thetas)
            if not (0 <= nx < len(xs) and 0 <= ny < len(ys)): continue
            if (nx, ny, nt) in seen: continue
            if ok(nx, ny, nt):
                seen.add((nx, ny, nt)); q.append((nx, ny, nt))
    return False

def min_D(W, g, **kw):
    D = 0.8
    while D < 4.01:
        if solvable(W, g, round(D, 2), **kw): return round(D, 2)
        D += 0.05
    return None

if __name__ == "__main__":
    print("W(m)  g(m)  min landing depth D(m)  [sofa 2.5 x 0.95]")
    for W in (1.0, 1.1, 1.2, 1.3, 1.4):
        for g in (0.1, 0.2):
            print(f"{W:4.2f}  {g:4.2f}  {min_D(W, g)}")
