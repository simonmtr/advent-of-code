def part2(text: str) -> int | str:
    text = text.replace('\n', '')
    for i in range(1, len(text)):
        d = {}
        f = True
        for j, c in enumerate(text, start=1):
            if c == "?":
                continue
            elif (j % i) not in d:
                d[j % i] = c
            elif c in d[j % i]:
                continue
            else:
                f = False
                break
        if f:
            return i
    return 1


