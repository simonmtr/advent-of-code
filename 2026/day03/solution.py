"""Advent of Code solution. Run: python solution.py [INPUT_PATH] (defaults to input.txt here)."""

import collections
import sys
import time
from collections.abc import Callable
from itertools import combinations
from pathlib import Path


def parse(text: str) -> list[str]:
    return text.splitlines()


def part1(text: str) -> int | str:
    lines = parse(text)
    xys = set()
    allpoints = collections.defaultdict(list)
    for x, line in enumerate(lines):
        for y, ch in enumerate(line):
            if ch == '#':
                xys.add((x, y))
                allpoints[x].append(y)
    for k, v in allpoints.items():
        allpoints[k] = list(combinations(v, 2))
    res = 0
    for x, ypoints in allpoints.items():
        for y1, y2 in ypoints:
            dist = y2 - y1
            if (x + dist, y2) in xys and (x + dist, y1) in xys:
                res += 1
    return res


def part1_rectangles(text: str) -> int | str:
    lines = parse(text)
    allpoints = collections.defaultdict(list)
    for x, line in enumerate(lines):
        for y, ch in enumerate(line):
            if ch == '#':
                allpoints[x].append(y)
    for k, v in allpoints.items():
        allpoints[k] = list(combinations(v, 2))
    print(allpoints)
    seenpoints = collections.defaultdict(int)
    for _, points in allpoints.items():
        for point in points:
            seenpoints[point] += 1
    res = 0
    for _, count in seenpoints.items():
        res += count * (count - 1) / 2
    return int(res)


def part2(text: str) -> int | str:
    lines = parse(text)
    nogroupallpoints = set()
    for x, line in enumerate(lines):
        for y, ch in enumerate(line):
            if ch == '#':
                nogroupallpoints.add((x, y))
    allp = combinations(nogroupallpoints, 2)
    foundrects = set()
    for p in allp:
        x1, y1, x2, y2 = p[0][0], p[0][1], p[1][0], p[1][1]
        dist1 = x2 - x1
        dist2 = y2 - y1
        if (x1 - dist2, y1 + dist1) in nogroupallpoints and (
            x2 - dist2,
            y2 + dist1,
        ) in nogroupallpoints:
            foundrects.add(
                frozenset({(x1, y1), (x2, y2), (x1 - dist2, y1 + dist1), (x2 - dist2, y2 + dist1)})
            )
    return len(foundrects)


def print_part_answer_with_run_time(
    label: str, solve_part: Callable[[str], int | str], text: str
) -> None:
    start_seconds = time.perf_counter()
    try:
        answer = solve_part(text)
    except NotImplementedError:
        print(f'{label}: not solved yet')
        return
    elapsed_milliseconds = (time.perf_counter() - start_seconds) * 1000
    print(f'{label}: {answer}  ({elapsed_milliseconds:.1f} ms)')


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('input.txt')
    if not input_path.is_file():
        sys.exit(f'Input file not found: {input_path}')
    text = input_path.read_text()
    print_part_answer_with_run_time('Part 1', part1, text)
    print_part_answer_with_run_time('Part 2', part2, text)


if __name__ == '__main__':
    main()
