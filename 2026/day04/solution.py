import collections
import itertools


def checkvalid(short: str, long: str) -> bool:
    short = short * 1000
    short = short[0 : len(long)]
    valid = True
    for i in range(len(short)):
        if short[i] != long[i] and long[i] != '?':
            valid = False
    return valid


ways = ['r', 'o', 'y', 'g', 'b', 'v']


def bfs(start: str, goal: str):
    queue = collections.deque([start])
    seen = set()
    seen.add(start)

    while queue:
        s = queue.popleft()
        if len(s) > len(goal):
            break
        poss = []

        for w in ways:
            poss.append(s + w)
        for subs in poss:
            if subs in seen:
                continue
            if checkvalid(subs, goal):
                print(f'Valid: {subs}')
            seen.add(subs)
            queue.append(subs)
    return seen


def part1_2(text: str) -> int | str:
    lines = text.splitlines()
    possibles = set()

    checkisvalid = checkvalid('bvbg', '??bg?v??')
    print(f'valid = {checkisvalid}')

    for line in lines:
        abc = bfs('r', line)
        print(abc)

    res = 0
    for p in possibles:
        res = min(res, len(p))
    return res


def part1(text: str) -> int | str:
    lines = text.splitlines()
    possibles = set()
    shortest = 1000
    for line in lines:
        for i in range(len(line)):
            com = list(itertools.product(ways, repeat=i))
            for c in com:
                if checkvalid(''.join(c), line):
                    shortest = min(shortest, len(c))
        repl = 0
        for i in range(shortest):
            if line[i] == '?':
                repl += 1
        print(repl)
        return repl


def part2(text: str) -> int | str:
    lines = text.splitlines()
    raise NotImplementedError
