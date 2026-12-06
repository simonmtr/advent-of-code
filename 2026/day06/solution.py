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


def part1(text: str) -> int | str:
    lines = text.splitlines()
    mapdict = defaultdict(list)
    for line in lines:
        x, nbs = splitconns(line)
        for nb in nbs:
            mapdict[x].append(nb)
            mapdict[nb].append(x)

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
    raise NotImplementedError
