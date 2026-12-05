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


def part2(text: str) -> int | str:
    lines = text.splitlines()
    raise NotImplementedError


print(part1('[9] [*9] [/2] [1->9] [oct] [bksp]'))
