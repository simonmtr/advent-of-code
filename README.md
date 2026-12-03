# advent-of-code

My [Advent of Code](https://adventofcode.com) solutions, one folder per year and day (`2026/day01`, …). Each day is solved in one language; templates exist for Python and C++.

## No AI in the solutions

**Every puzzle solution in this repo is written by me, by hand. No AI (Claude or any other) was used to solve, write, debug or improve them.**

- Covered: everything in the year folders (`2026/`, …).
- Not covered: the tooling around them, which was written with support from [Claude](https://claude.ai): the `aoc.py` helper, the runners in `runners/`, the empty day templates in `template/`, the pre-commit hook and the project setup. None of it contains puzzle logic.

## Setup

- Python 3.12 or newer.
- Dev tools (`ruff`): `uv sync`, or `python -m venv .venv && .venv/bin/pip install --group dev` (pip ≥ 25.1). Then activate the venv (`source .venv/bin/activate`) or prefix commands with `uv run`.
- C++ days: `g++-15` (Homebrew GCC; Apple's clang has no `bits/stdc++.h`). To use another compiler, set `AOC_CXX`, e.g. `AOC_CXX=g++`. Flags match `problems/template.cpp` in [competitive-programming](https://github.com/simonmtr/competitive-programming).
- Session cookie: log in at adventofcode.com, copy the `session` cookie from the browser's dev tools, and put it in `~/.config/advent-of-code/session` (or the `AOC_SESSION` environment variable).
- Enable the pre-commit hook, which blocks committing `input*.txt`, `example*.txt` and `expected*.txt`: `git config core.hooksPath .githooks`.

### Faster C++ builds (optional)

Most of a C++ build is spent parsing `bits/stdc++.h` (about 1.2 s; about 0.5 s with a precompiled header). To precompile it once, next to the header the compiler uses:

```sh
HEADER=$(echo '#include <bits/stdc++.h>' | g++-15 -std=c++17 -x c++ -H -fsyntax-only - 2>&1 \
  | grep -m1 'bits/stdc++.h' | awk '{print $2}')
g++-15 -std=c++17 -O2 -x c++-header "$HEADER" -o "$HEADER.gch"
```

- GCC then uses `stdc++.h.gch` automatically, for this repo and for competitive-programming (same flags).
- `-std` and `-O` must match the build flags in `aoc.py` (`CXX_FLAGS`); warning flags don't matter. If they don't match, `aoc.py` prints a `-Winvalid-pch` warning and the build is just slow again.
- Redo it after `brew upgrade gcc` (the header moves to a new version folder). The `.gch` file is about 100 MB; delete it to undo.

## Daily use

```sh
python aoc.py new 2026 1             # create 2026/day01 from template/python/, fetch the input once unlocked
python aoc.py new 2026 2 --lang cpp  # same with template/cpp/
# write part1/part2 in the day's solution file; paste the example into example1.txt
# and its answer into expected1.txt; the same for part 2 with example2.txt and expected2.txt
python aoc.py test 2026 1            # check both parts on their examples against expectedN.txt
python aoc.py test 2026 1 2          # check only part 2 (example2.txt against expected2.txt)
python aoc.py run 2026 1             # run on input.txt
```

`new` creates `example1.txt`, `example2.txt`, `expected1.txt` and `expected2.txt` empty. Each expected file holds just the answer (`42`). Part N is tested on `exampleN.txt` against `expectedN.txt`, and skipped while either is empty; when both parts share the example, paste it into both files. `test` shows the solution's own output, debug prints included, before each PASS or FAIL.

Puzzles unlock at midnight US Eastern. `python aoc.py fetch 2026 1` downloads an input on its own; it never re-downloads one already on disk. Answers are submitted by hand. `run` and `test` tell the language from the solution file (`solution.py` or `solution.cpp`) and build C++ into the day's `bin/` first.

A Python `solution.py` holds only `part1(text)` and `part2(text)`; `runners/python_runner.py` reads the input, calls both and prints the answers with their run times. Raise `NotImplementedError` in a part to show it as not solved yet. A C++ `solution.cpp` likewise holds only `part1` and `part2`; `runners/cpp_runner.h` holds `main` and the timing, and a part returning `NOT_SOLVED_YET` (-1) shows as not solved yet.

To add a language: put its template in `template/<name>/` (its files are copied as they are) and add a `Language` entry to `LANGUAGES` in `aoc.py`. Running it must print `Part 1: ANSWER` and `Part 2: ANSWER` lines.

Puzzle inputs, examples, example answers and puzzle text are not in this repo, at the request of Advent of Code's author: see https://adventofcode.com.
