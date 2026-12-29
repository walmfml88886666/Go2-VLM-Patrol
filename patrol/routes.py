"""Metric grid search for one robot. All station coordinates are cell centres."""
from dataclasses import dataclass
from heapq import heappush, heappop
from math import atan2, dist, hypot, pi, remainder
from functools import lru_cache

STEP = .4
# Circumscribed disk for the portable planar proxy. The articulated rig
# uses a separate swept body test.
RADIUS = .48
MOVES = [(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]


@dataclass(frozen=True)
class Map:
    width: int
    height: int
    obstacles: frozenset

    @lru_cache(maxsize=32000)
    def gap(self, p):
        x, y = p
        border = min(x+.5, y+.5, self.width-.5-x, self.height-.5-y)
        return min([border] + [hypot(max(0,abs(x-a)-.5), max(0,abs(y-b)-.5))
                               for a,b in self.obstacles])*STEP-RADIUS

    @lru_cache(maxsize=32000)
    def edge(self, a, b):
        # Distance to the occupied set is 1-Lipschitz. Subtract the
        # furthest distance between a segment point and its nearest sample.
        return min(self.gap((a[0]+(b[0]-a[0])*i/4, a[1]+(b[1]-a[1])*i/4))
                   for i in range(5)) - STEP*dist(a,b)/8

    def valid(self, path):
        return bool(path) and self.gap(path[0]) >= 0 and all(
            0 < dist(a,b) <= 2**.5 and self.edge(a,b) >= 0
            for a,b in zip(path,path[1:]))

    def search(self, start, goal, risk):
        if min(self.gap(start), self.gap(goal)) < 0:
            return ()
        q = [(0., 0., start)]
        parent, costs = {start: None}, {start: 0.}
        while q:
            _, g, p = heappop(q)
            if g != costs[p]:
                continue
            if p == goal:
                path = []
                while p is not None:
                    path.append(p)
                    p = parent[p]
                return tuple(reversed(path))
            for dx, dy in MOVES:
                n = p[0]+dx, p[1]+dy
                gap = self.edge(p,n)
                if gap < 0:
                    continue
                cost = g + hypot(dx,dy)*(1+risk*max(.8-gap,0)**2)
                if cost < costs.get(n, float('inf')):
                    costs[n], parent[n] = cost, p
                    heappush(q, (cost+dist(n,goal), cost, n))
        return ()

    def options(self, start, goal):
        paths = []
        for risk in (0, .6, 3., 15.):
            path = self.search(start,goal,risk)
            if path not in paths and self.valid(path):
                paths.append(path)
        return paths

    def describe(self, path, yaw=0.):
        edges = list(zip(path,path[1:]))
        angles = [atan2(b[1]-a[1],b[0]-a[0]) for a,b in edges]
        turns = [remainder(b-a,2*pi) for a,b in zip([yaw]+angles,angles)]
        return [STEP*sum(dist(a,b) for a,b in edges),
                min((self.edge(a,b) for a,b in edges),default=self.gap(path[0])),
                sum(map(abs,turns)), turns[0] if turns else 0.]


def yard(case):
    if case not in ('clear','boxes','closure','sealed','crossing'):
        raise ValueError(case)
    occupied = {(x,y) for x in range(9,15) for y in range(3,6)}
    occupied |= {(x,y) for x in range(18,24) for y in range(14,17)}
    if case == 'boxes':
        occupied |= {(12,10),(17,9)}
    if case == 'closure':
        occupied |= {(16,y) for y in range(2,14)}
    if case == 'sealed':
        occupied |= {(27,10)}
    return Map(32,20,frozenset(occupied))


def patrol(case, rank=None):
    """Report each leg and keep the blocked destination at the queue head."""
    world = yard(case)
    p = (3,10)
    queue = [(27,10),(27,4),(3,10)]
    trail, arrived, decisions = [p], [], []
    inserted = False
    yaw = 0.
    while queue:
        goal = queue[0]
        paths = world.options(p,goal)
        if not paths:
            break
        rows = [world.describe(path,yaw) for path in paths]
        i, reason = 0, 'geometry'
        if rank and len(paths)>1:
            if hasattr(rank,'at_pose'):
                i, reason = rank.at_pose(world,p,yaw,rows)
            else:
                i, reason = rank(rows)
        if type(i) is not int or not 0<=i<len(paths):
            i, reason = 0, 'fallback'
        path = paths[i]
        if path[-1]!=goal or not world.valid(path):
            break
        decisions.append(dict(paths=paths,rows=rows,selected=i,status=reason))
        for nxt in path[1:]:
            if case=='crossing' and not inserted and p[0]>=8:
                # A cart enters the aisle and stays there. Replan at rest.
                world = Map(world.width,world.height,world.obstacles|{(14,10),(14,11)})
                inserted = True
                break
            if world.edge(p,nxt)<0:
                raise ValueError('stale path')
            yaw = atan2(nxt[1]-p[1],nxt[0]-p[0])
            p = nxt
            trail.append(p)
        if p==goal:
            arrived.append(queue.pop(0))
    return dict(case=case,arrived=arrived,pending=queue,trail=trail,
                decisions=decisions,obstacles=sorted(world.obstacles),
                meters=round(sum(dist(a,b) for a,b in zip(trail,trail[1:]))*STEP,3))
