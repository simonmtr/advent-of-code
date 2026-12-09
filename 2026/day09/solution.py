import collections

input = ""
with open("9.txt", "r") as file:
    input = file.read()

traces = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
dirs = {"|": [0, 2], "-": [1, 3], "F": [1, 2], "7": [2, 3], "L": [0, 1], "J": [0, 3]}
dirmapping = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}
oppdir = {0: 2, 1: 3, 2: 0, 3: 1}


def getoptions(x: int, y: int, possibles: dict):
    options = set()
    for poss in possibles[(x, y)]:
        conns = dirs[poss]
        valid = True
        for directs, (change_x, change_y) in dirmapping.items():
            nb = (x + change_x, y + change_y)
            nboptions = {"#"}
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
            if c == "#":
                continue
            if c == ".":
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
        print(f"{p}:{ps}")
        print("\n")
    print(twos)
    for (x, y), poss in possibles.items():
        if len(poss) != 1:
            continue
        tile = 1 + y + 1000 * x
        p = poss.pop()
        res += traces[p] * tile
    return res


def isloop(possibles):

    pass


def dfs(x: int, y: int, possibles: dict):

    newposs = getoptions(x, y, possibles)


def part2_1(height, width, mainboard, amountofblocks):
    possibles = {}
    for x in range(width):
        for y in range(height):
            c = mainboard[y][x]
            if c == "#":
                continue
            if c == ".":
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
    return possibles


def part2(text):
    lines = text.splitlines()
    amountofblocks = 0
    for line in lines:
        c = collections.Counter(line)
        amountofblocks += c["#"]
    height = len(lines)
    width = len(lines[0])
    possibles = {}
    mainboard = [list(line) for line in lines]

    possibles = part2_1(height, width, mainboard, amountofblocks)

    canmutate = []
    for p, ps in possibles.items():
        if len(ps) > 1:
            canmutate.append((p, ps))
    found = {}
    i = 0
    for cm in canmutate:
        if len(found.keys()) > 0:
            break
        cm_poss = part2_1(height, width, mainboard, amountofblocks)
        print(i)
        for p, ps in cm_poss.items():
            if len(ps) > 1:
                break
            else:
                found = cm_poss
        i += 1

    possibles = found

    res = 0
    for (x, y), poss in possibles.items():
        if len(poss) != 1:
            continue
        tile = 1 + y + 1000 * x
        p = poss.pop()
        res += traces[p] * tile
    return res


print(part1(input))
print(part2(input))
