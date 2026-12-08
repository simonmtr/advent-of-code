from math import isqrt


def part1(text: str) -> int | str:
    lines = text.splitlines()
    seed = ''
    pwstart = 0
    pwlen = 0
    for line in lines:
        sp = line.split()
        if line.startswith('Seed'):
            seed = sp[-1]
        elif line.startswith('Password start'):
            pwstart = int(sp[-1])
        elif line.startswith('Password le'):
            pwlen = int(sp[-1])
    l, r = 0, 1
    while len(seed) < (pwstart + pwlen):
        toadd = seed[l:r]
        seed += toadd[::-1]
        l += 1
        r += 2
    pwend = pwstart + pwlen - 1
    pwstart -= 1
    res = seed[pwstart:pwend]
    return res


def part2(text: str) -> int | str:
    lines = text.splitlines()
    seed = ''
    pwstart = 0
    pwlen = 0
    for line in lines:
        sp = line.split()
        if line.startswith('Seed'):
            seed = sp[-1]
        elif line.startswith('Password start'):
            pwstart = int(sp[-1])
        elif line.startswith('Password le'):
            pwlen = int(sp[-1])
    pwstart += 100000000000000

    positions = []
    targetlen = 0
    for i in range(pwstart - 1, pwstart + 8):
        positions.append(i)
        targetlen = max(i, targetlen)
    targetlen += 1

    l, r = 0, 1
    while len(seed) < (pwstart + pwlen):
        toadd = seed[l:r]
        seed += toadd[::-1]
        l += 1
        r += 2
    pwend = pwstart + pwlen - 1
    pwstart -= 1
    res = seed[pwstart:pwend]
    return res
