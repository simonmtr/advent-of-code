"""Runs a Python day: imports part1/part2 from its solution file, prints answers and run times.

Usage: python runners/python_runner.py SOLUTION_PATH INPUT_PATH
"""

import importlib.util
import sys
import time
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

PART_FUNCTION_NAMES = ('part1', 'part2')


def load_solution_module(solution_path: Path) -> ModuleType:
    # Lets a solution import helper files that sit next to it.
    sys.path.insert(0, str(solution_path.parent))
    spec = importlib.util.spec_from_file_location('solution', solution_path)
    if spec is None or spec.loader is None:
        sys.exit(f'Cannot load {solution_path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    solution_path, input_path = Path(sys.argv[1]), Path(sys.argv[2])
    if not input_path.is_file():
        sys.exit(f'Input file not found: {input_path}')
    text = input_path.read_text()
    module = load_solution_module(solution_path)
    for part_number, function_name in enumerate(PART_FUNCTION_NAMES, start=1):
        solve_part = getattr(module, function_name, None)
        if solve_part is None:
            sys.exit(f'{solution_path} has no {function_name}(text) function.')
        print_part_answer_with_run_time(f'Part {part_number}', solve_part, text)


if __name__ == '__main__':
    main()
