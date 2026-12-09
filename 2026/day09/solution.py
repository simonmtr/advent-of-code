import collections

input = ''
with open('9.txt', 'r') as file:
    input = file.read()

traces = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
dirs = {'|': [0, 2], '-': [1, 3], 'F': [1, 2], '7': [2, 3], 'L': [0, 1], 'J': [0, 3]}
dirmapping = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}
oppdir = {0: 2, 1: 3, 2: 0, 3: 1}


def getoptions(x: int, y: int, possibles: dict):
    options = set()
    for poss in possibles[(x, y)]:
        conns = dirs[poss]
        valid = True
        for directs, (change_x, change_y) in dirmapping.items():
            nb = (x + change_x, y + change_y)
            nboptions = {'#'}
            if nb in possibles:
                nboptions = possibles[nb]
            hasnb = False
            for nboption in nboptions:
                nbconns = dirs.get(nboption, set())
                curcons = directs in conns
                nbcons = oppdir[directs] in nbconns
                if curcons == nbcons:
                    hasnb = True
                    break
            if not hasnb:
                valid = False
                break
        if valid:
            options.add(poss)
    return options


def part1(text):
    lines = text.splitlines()
    height = len(lines)
    width = len(lines[0])

    possibles = {}
    mainboard = [list(line) for line in lines]
    for x in range(width):
        for y in range(height):
            c = mainboard[y][x]
            if c == '#':
                continue
            if c == '.':
                possibles[(x, y)] = set(traces.keys())
            else:
                possibles[(x, y)] = c
    while True:
        changedthisround = False
        for (x, y), poss in possibles.items():
            opts = getoptions(x, y, possibles)
            if opts != possibles[(x, y)]:
                possibles[(x, y)] = opts
                changedthisround = True
        if not changedthisround:
            break

    res = 0
    twos = 0
    for p, ps in possibles.items():
        if len(ps) == 2:
            twos += 1
        print(f'{p}:{ps}')
        print('\n')
    print(twos)
    for (x, y), poss in possibles.items():
        if len(poss) != 1:
            continue
        tile = 1 + y + 1000 * x
        p = poss.pop()
        res += traces[p] * tile
    return res


def change(possibles, changed=None):
    while True:
        changedthisround = False
        for (x, y), poss in possibles.items():
            opts = getoptions(x, y, possibles)
            if not opts:
                return False
            if opts != poss:
                possibles[(x, y)] = opts
                changedthisround = True
                if changed is not None:
                    changed.append((x, y))
        if not changedthisround:
            return True


def looplen(possibles, start):
    if len(possibles[start]) != 1:
        return None
    pos, f = start, None
    steps = 0
    while True:
        shape = next(iter(possibles[pos]))
        direct = next(d for d in dirs[shape] if d != f)
        dir_x, dir_y = dirmapping[direct]
        pos = (pos[0] + dir_x, pos[1] + dir_y)
        f = oppdir[direct]
        steps += 1
        if pos == start:
            return steps
        if len(possibles[pos]) != 1:
            return None


def isloop(possibles):
    if any(len(opts) != 1 for opts in possibles.values()):
        return False
    isloop = looplen(possibles, next(iter(possibles)))
    return isloop == len(possibles)


def closeloop(possibles, start):
    l = looplen(possibles, start)
    return l is not None and l < len(possibles)


def dfs(possibles: dict, alreadyguessed=None):
    changed = [alreadyguessed] if alreadyguessed else []
    if not change(possibles, changed):
        return None
    if any(closeloop(possibles, p) for p in changed):
        return None
    unknown = []
    for p, opts in possibles.items():
        if len(opts) > 1:
            unknown.append((p, opts))
    if not unknown:
        if isloop(possibles):
            return possibles
        return None
    pos, options = 0, None
    for p, opt in unknown:
        if options is None or len(options) > len(opt):
            pos = p
            options = opt

    for opt in options:
        newposs = {}
        for p, opts in possibles.items():
            newposs[p] = set(opts)

        newposs[pos] = {opt}
        res = dfs(newposs, pos)
        if res is not None:
            return res
    return None


def part2_1(height, width, mainboard, amountofblocks):
    possibles = {}
    for x in range(width):
        for y in range(height):
            c = mainboard[y][x]
            if c == '#':
                continue
            if c == '.':
                possibles[(x, y)] = set(traces.keys())
            else:
                possibles[(x, y)] = {c}
    if not change(possibles):
        return None
    return possibles


def part2(text):
    lines = text.splitlines()
    height = len(lines)
    width = len(lines[0])

    mainboard = [list(line) for line in lines]
    possibles = part2_1(height, width, mainboard, 0)

    resultmap = dfs(possibles)

    res = 0
    for (x, y), poss in resultmap.items():
        if len(poss) != 1:
            continue
        tile = 1 + y + 1000 * x
        p = poss.pop()
        res += traces[p] * tile
    return res


print(part1(input))
print(part2(input))
