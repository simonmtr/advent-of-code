"""Advent of Code solution. Run: python solution.py [INPUT_PATH] (defaults to input.txt here)."""

import collections
import sys
import time
from collections.abc import Callable
from pathlib import Path


def parse(text: str) -> list[str]:
    return text.splitlines()


def part1(text: str) -> int | str:
    lines = parse(text)[0]
    colors = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    prev = 'r'
    res = 0
    for i in lines:
        addi = (colors[i] - colors[prev]) % 6
        if addi == 0:
            addi = 6
        res += addi
        prev = i
    return res


def part2(text: str) -> int | str:
    lines = parse(text)[0]
    c = collections.Counter(lines)
    colors = {'r': 0, 'v': 5, 'b': 4, 'g': 3, 'y': 2, 'o': 1}
    res = 0
    prev = 'r'
    for k, _ in colors.items():
        while c[k] != 0:
            addi = (colors[k] - colors[prev]) % 6
            if addi == 0:
                addi = 6
            c[k] -= 1
            res += addi
            prev = k

    return res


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
