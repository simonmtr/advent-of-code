import collections
import itertools


def inputparser(chars: str, curnum: int) -> int:
    c = chars.strip('[').strip(']')

    if len(c) == 1:
        return int(str(curnum) + c)
    elif c.startswith('*'):
        return curnum * int(c[1:])
    elif c.startswith('/'):
        return curnum // int(c[1:])
    elif c.startswith('o'):
        return int(oct(curnum)[2:])
    elif c.startswith('b'):
        if curnum < 10:
            return 0
        return int(str(curnum)[:-1])
    else:
        lrnums = c.split('->')
        res = ''
        for digit in str(curnum):
            if digit == lrnums[0]:
                res += lrnums[-1]
                continue
            res += digit
        return int(res)


def part1(text: str) -> int | str:
    lines = text.splitlines()
    res = 0
    foundnumbers = set()
    for line in lines:
        btns = line.split(' ')
        cmbn = list(itertools.product(btns, repeat=3))
        for combo in cmbn:
            start = 0
            print(f'checking : {combo}')
            for btn in combo:
                start = inputparser(btn, start)
            if start not in foundnumbers:
                res += start
                foundnumbers.add(start)

    return res


def inputparser_2(chars: str, curnum: int) -> int:
    c = chars.strip('[').strip(']')
    rtrn = 0
    if len(c) == 1:
        if curnum > 999:
            return curnum
        return int(str(curnum if curnum else '') + c)
    elif c.startswith('*'):
        rtrn = curnum * int(c[1:])
    elif c.startswith('/'):
        rtrn = curnum // int(c[1:])
    elif c.startswith('o'):
        rtrn = int(oct(curnum)[2:])
    elif c.startswith('b'):
        if curnum < 10:
            return 0
        rtrn = int(str(curnum)[:-1])
    else:
        lrnums = c.split('->')
        res = ''
        for digit in str(curnum):
            if digit == lrnums[0]:
                res += lrnums[-1]
                continue
            res += digit
        rtrn = int(res)
    if rtrn > 9999:
        return curnum
    return rtrn


def bfs(btns: list[str]) -> set:
    numsreachable = set()
    numsreachable.add(0)
    queue = collections.deque([0])
    while queue:
        crnt = queue.popleft()
        for btn in btns:
            btnres = inputparser_2(btn, crnt)
            if btnres not in numsreachable:
                numsreachable.add(btnres)
                queue.append(btnres)
    return numsreachable


def part2(text: str) -> int | str:
    lines = text.splitlines()
    res = 0
    for line in lines:
        btns = line.split(' ')
        numsrable = bfs(btns)
        res += sum(numsrable)
    return res
