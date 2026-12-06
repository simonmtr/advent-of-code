from collections import defaultdict
import collections


def splitconns(s: str) -> tuple[int, list[int]]:
    lr = s.split('-')
    rtlist = lr[1].split(',')
    returnlist = [int(x) for x in rtlist]
    return (int(lr[0]), returnlist)


def bfs(mp: dict, start: int) -> dict:
    dstncs = {start: 0}
    queue = collections.deque([start])

    while queue:
        crnt = queue.popleft()

        for nb in mp[crnt]:
            if nb not in dstncs:
                dstncs[nb] = dstncs[crnt] + 1
                queue.append(nb)
    return dstncs


def getmapdict(lns: list) -> dict:
    mapdict = defaultdict(list)
    for line in lns:
        x, nbs = splitconns(line)
        for nb in nbs:
            mapdict[x].append(nb)
            mapdict[nb].append(x)
    return mapdict


def part1(text: str) -> int | str:
    lines = text.splitlines()
    mapdict = getmapdict(lines)
    corners = []
    for k, v in mapdict.items():
        if len(v) == 2:
            corners.append(k)
    distances = {}
    for corner in corners:
        distances[corner] = bfs(mapdict, corner)

    for point in mapdict:
        diststocorners = set()
        for v in distances.values():
            diststocorners.add(v[point])
        if len(diststocorners) == 1:
            return point
    return -1


def part2(text: str) -> int | str:
    lines = text.splitlines()
    coords = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    mapdict = getmapdict(lines)

    dist_1 = bfs(mapdict, 1)[2026]
    dist_2 = bfs(mapdict, 2)[2026]
    dist_3 = bfs(mapdict, 3)[2026]

    maxdist1x = coords[1][0] + dist_1 + 1
    mindist1x = coords[1][0] - dist_1
    possibles = []
    for x in range(mindist1x, maxdist1x):
        rest = dist_1 - abs(x - coords[1][0])
        mindist1y = coords[1][1] - rest
        maxdist1y = coords[1][1] + rest + 1

        for y in range(mindist1y, maxdist1y):
            if y != (coords[1][1] + rest):
                continue
            if (abs(x - coords[2][0]) + abs(y - coords[2][1]) == dist_2) and (
                abs(x - coords[3][0]) + abs(y - coords[3][1]) == dist_3
            ):
                possibles.append((x, y))
    print(possibles)
    return '-1, -1'
