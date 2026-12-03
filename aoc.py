"""Helper CLI for Advent of Code: create a day from a template, fetch its input, run and test it.

Usage:
    python aoc.py new YEAR DAY [--lang {python,cpp}]
    python aoc.py fetch YEAR DAY
    python aoc.py run YEAR DAY
    python aoc.py test YEAR DAY [PART]

`run` runs the day's solution on input.txt. `test` runs it on exampleN.txt for part N (both parts,
or only PART) and compares the part's answer with expectedN.txt; a part whose example or expected
file is empty is skipped. Both find the day's language from its solution file.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REPO_DIRECTORY = Path(__file__).resolve().parent
TEMPLATE_DIRECTORY = REPO_DIRECTORY / 'template'
RUNNER_DIRECTORY = REPO_DIRECTORY / 'runners'
PYTHON_RUNNER_PATH = RUNNER_DIRECTORY / 'python_runner.py'
SESSION_FILE_PATH = Path.home() / '.config' / 'advent-of-code' / 'session'
SESSION_ENVIRONMENT_VARIABLE = 'AOC_SESSION'
USER_AGENT = 'github.com/simonmtr/advent-of-code by 12691887+simonmtr@users.noreply.github.com'
PUZZLE_UNLOCK_TIME_ZONE = ZoneInfo('America/New_York')
FIRST_YEAR = 2015
FIRST_YEAR_WITH_TWELVE_DAYS = 2025
REQUEST_TIMEOUT_SECONDS = 30
CXX_ENVIRONMENT_VARIABLE = 'AOC_CXX'
DEFAULT_CXX = 'g++-15'
# Same as competitive-programming; -Winvalid-pch only warns when a precompiled header can't be used.
CXX_FLAGS = ('-std=c++17', '-O2', '-Wall', '-Wextra', '-Wshadow', '-Wconversion', '-Winvalid-pch')
PART_NUMBERS = (1, 2)
# A solution prints "Part 1: ANSWER  (1.2 ms)"; expectedN.txt holds just the answer.
PART_LINE_PATTERN = re.compile(r'^(Part [12]):[ \t]*(.*?)(?:  \([0-9.]+ ms\))?[ \t]*$')


class AocError(Exception):
    """An error with a message meant for the user; printed without a traceback."""


@dataclass(frozen=True)
class Language:
    """How to build and run a day written in one language; its template is template/<name>/."""

    name: str
    solution_file_name: str
    build_command: Callable[[Path], list[str]] | None
    run_command: Callable[[Path], list[str]]
    reads_input_from_stdin: bool

    @property
    def template_directory(self) -> Path:
        return TEMPLATE_DIRECTORY / self.name


def build_cpp_command(day_directory: Path) -> list[str]:
    compiler = os.environ.get(CXX_ENVIRONMENT_VARIABLE, DEFAULT_CXX)
    binary_path = day_directory / 'bin' / 'solution'
    return [
        compiler,
        *CXX_FLAGS,
        f'-I{RUNNER_DIRECTORY}',
        str(day_directory / 'solution.cpp'),
        '-o',
        str(binary_path),
    ]


LANGUAGES = {
    language.name: language
    for language in (
        Language(
            name='python',
            solution_file_name='solution.py',
            build_command=None,
            run_command=lambda day_directory: [
                sys.executable,
                str(PYTHON_RUNNER_PATH),
                str(day_directory / 'solution.py'),
            ],
            reads_input_from_stdin=False,
        ),
        Language(
            name='cpp',
            solution_file_name='solution.cpp',
            build_command=build_cpp_command,
            run_command=lambda day_directory: [str(day_directory / 'bin' / 'solution')],
            reads_input_from_stdin=True,
        ),
    )
}
DEFAULT_LANGUAGE_NAME = 'python'


@dataclass(frozen=True)
class PuzzleDay:
    year: int
    day: int

    def __post_init__(self) -> None:
        if self.year < FIRST_YEAR:
            raise AocError(f'Advent of Code starts in {FIRST_YEAR}, got year {self.year}.')
        last_day = 12 if self.year >= FIRST_YEAR_WITH_TWELVE_DAYS else 25
        if not 1 <= self.day <= last_day:
            raise AocError(f'Day must be between 1 and {last_day} for {self.year}, got {self.day}.')

    @property
    def directory(self) -> Path:
        return REPO_DIRECTORY / str(self.year) / f'day{self.day:02d}'

    @property
    def input_url(self) -> str:
        return f'https://adventofcode.com/{self.year}/day/{self.day}/input'

    @property
    def unlock_time(self) -> datetime:
        return datetime(self.year, 12, self.day, tzinfo=PUZZLE_UNLOCK_TIME_ZONE)

    def is_unlocked(self) -> bool:
        return datetime.now(UTC) >= self.unlock_time


def read_session_cookie() -> str:
    session_cookie = os.environ.get(SESSION_ENVIRONMENT_VARIABLE, '').strip()
    if not session_cookie and SESSION_FILE_PATH.is_file():
        session_cookie = SESSION_FILE_PATH.read_text().strip()
    if not session_cookie:
        raise AocError(
            'No session cookie found.\n'
            f'Set the {SESSION_ENVIRONMENT_VARIABLE} environment variable, or put the cookie in '
            f'{SESSION_FILE_PATH}.\n'
            'To get it: log in at https://adventofcode.com, open the browser dev tools, and copy '
            'the value of the "session" cookie (Application/Storage tab, Cookies).'
        )
    return session_cookie


def download_input_text(puzzle_day: PuzzleDay, session_cookie: str) -> str:
    request = urllib.request.Request(
        puzzle_day.input_url,
        headers={'Cookie': f'session={session_cookie}', 'User-Agent': USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            return response.read().decode()
    except urllib.error.HTTPError as error:
        if error.code in (400, 404):
            raise AocError(
                f'Advent of Code answered {error.code} for {puzzle_day.input_url}: the session '
                'cookie is wrong or expired, or the puzzle is not unlocked yet.'
            ) from error
        raise AocError(
            f'Advent of Code answered {error.code} {error.reason} for {puzzle_day.input_url}.'
        ) from error
    except urllib.error.URLError as error:
        raise AocError(f'Network error while fetching the input: {error.reason}') from error
    except TimeoutError as error:
        raise AocError(
            f'Timed out after {REQUEST_TIMEOUT_SECONDS} s fetching the input.'
        ) from error


def fetch_input(puzzle_day: PuzzleDay) -> None:
    input_path = puzzle_day.directory / 'input.txt'
    if input_path.exists():
        print(f'{input_path.relative_to(REPO_DIRECTORY)} already exists, not fetching it again.')
        return
    if not puzzle_day.is_unlocked():
        unlock_time_local = puzzle_day.unlock_time.astimezone()
        raise AocError(
            f'{puzzle_day.year} day {puzzle_day.day} unlocks at '
            f'{unlock_time_local:%Y-%m-%d %H:%M %Z} (midnight US Eastern). Not fetching yet.'
        )
    session_cookie = read_session_cookie()
    input_text = download_input_text(puzzle_day, session_cookie)
    puzzle_day.directory.mkdir(parents=True, exist_ok=True)
    temporary_path = input_path.with_name('input.txt.part')
    temporary_path.write_text(input_text)
    temporary_path.replace(input_path)
    print(f'Saved input to {input_path.relative_to(REPO_DIRECTORY)}.')


def create_day_from_template(puzzle_day: PuzzleDay, language: Language) -> None:
    if puzzle_day.directory.exists():
        raise AocError(f'{puzzle_day.directory.relative_to(REPO_DIRECTORY)} already exists.')
    shutil.copytree(language.template_directory, puzzle_day.directory)
    for part_number in PART_NUMBERS:
        (puzzle_day.directory / f'example{part_number}.txt').touch()
        (puzzle_day.directory / f'expected{part_number}.txt').touch()
    print(f'Created {puzzle_day.directory.relative_to(REPO_DIRECTORY)} ({language.name}).')
    if puzzle_day.is_unlocked():
        fetch_input(puzzle_day)
    else:
        print('Puzzle not unlocked yet; run `fetch` once it is.')


def require_day_directory(puzzle_day: PuzzleDay) -> Path:
    if not puzzle_day.directory.is_dir():
        raise AocError(
            f'{puzzle_day.directory.relative_to(REPO_DIRECTORY)} does not exist; '
            f'run `python aoc.py new {puzzle_day.year} {puzzle_day.day}` first.'
        )
    return puzzle_day.directory


def detect_language(day_directory: Path) -> Language:
    found_languages = [
        language
        for language in LANGUAGES.values()
        if (day_directory / language.solution_file_name).is_file()
    ]
    if not found_languages:
        expected_names = ', '.join(language.solution_file_name for language in LANGUAGES.values())
        raise AocError(
            f'No solution file in {day_directory.relative_to(REPO_DIRECTORY)} '
            f'(looked for {expected_names}).'
        )
    if len(found_languages) > 1:
        found_names = ', '.join(language.solution_file_name for language in found_languages)
        raise AocError(
            f'{day_directory.relative_to(REPO_DIRECTORY)} has more than one solution file '
            f'({found_names}); keep one.'
        )
    return found_languages[0]


def build_solution(language: Language, day_directory: Path) -> None:
    if language.build_command is None:
        return
    (day_directory / 'bin').mkdir(exist_ok=True)
    command = language.build_command(day_directory)
    try:
        completed = subprocess.run(command, check=False)
    except FileNotFoundError as error:
        raise AocError(
            f'Compiler {command[0]!r} not found. Install it, or set the '
            f'{CXX_ENVIRONMENT_VARIABLE} environment variable to another compiler.'
        ) from error
    if completed.returncode != 0:
        raise AocError('Build failed.')


def run_built_solution(
    language: Language, day_directory: Path, input_path: Path, capture_stdout: bool
) -> subprocess.CompletedProcess[str]:
    """Runs an already built solution on one input file."""
    if not input_path.is_file():
        raise AocError(f'Input file not found: {input_path.relative_to(REPO_DIRECTORY)}')
    command = language.run_command(day_directory)
    if not language.reads_input_from_stdin:
        command.append(str(input_path))
    with input_path.open() as input_file:
        return subprocess.run(
            command,
            stdin=input_file if language.reads_input_from_stdin else None,
            stdout=subprocess.PIPE if capture_stdout else None,
            text=True,
            check=False,
        )


def run_solution(puzzle_day: PuzzleDay) -> int:
    day_directory = require_day_directory(puzzle_day)
    language = detect_language(day_directory)
    build_solution(language, day_directory)
    return run_built_solution(
        language, day_directory, day_directory / 'input.txt', capture_stdout=False
    ).returncode


def parse_part_answers(text: str) -> dict[int, str]:
    part_answers = {}
    for line in text.splitlines():
        match = PART_LINE_PATTERN.match(line.strip())
        if match:
            part_answers[int(match.group(1).removeprefix('Part '))] = match.group(2)
    return part_answers


def read_stripped_text(path: Path) -> str:
    return path.read_text().strip() if path.is_file() else ''


def run_tests(puzzle_day: PuzzleDay, only_part_number: int | None) -> int:
    day_directory = require_day_directory(puzzle_day)
    language = detect_language(day_directory)
    build_solution(language, day_directory)

    part_numbers = PART_NUMBERS if only_part_number is None else (only_part_number,)
    failed_count = 0
    for part_number in part_numbers:
        label = f'Part {part_number}'
        example_path = day_directory / f'example{part_number}.txt'
        expected_answer = read_stripped_text(day_directory / f'expected{part_number}.txt')
        if not read_stripped_text(example_path) or not expected_answer:
            print(
                f'=> {label}: SKIP (example{part_number}.txt or expected{part_number}.txt is empty)'
            )
            continue
        print(f'--- {label} on {example_path.name}')
        # Show the solution's own output, debug prints included; stderr passes straight through.
        completed = run_built_solution(language, day_directory, example_path, capture_stdout=True)
        print(completed.stdout, end='')
        if completed.returncode != 0:
            raise AocError(
                f'The solution exited with code {completed.returncode} on {example_path.name}.'
            )
        actual_answer = parse_part_answers(completed.stdout).get(part_number)
        if actual_answer == expected_answer:
            print(f'=> {label}: PASS ({actual_answer})')
        else:
            failed_count += 1
            print(f'=> {label}: FAIL (expected {expected_answer}, got {actual_answer})')
    return 1 if failed_count else 0


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='Advent of Code helper.')
    subparsers = parser.add_subparsers(dest='command', required=True)
    for command, help_text in (
        ('new', 'create YEAR/dayDD from a template, then fetch the input if unlocked'),
        ('fetch', 'download the input to YEAR/dayDD/input.txt'),
        ('run', "run the day's solution on input.txt"),
        ('test', 'run part N on exampleN.txt and compare with expectedN.txt (both parts or PART)'),
    ):
        subparser = subparsers.add_parser(command, help=help_text)
        subparser.add_argument('year', type=int)
        subparser.add_argument('day', type=int)
        if command == 'new':
            subparser.add_argument(
                '--lang',
                choices=sorted(LANGUAGES),
                default=DEFAULT_LANGUAGE_NAME,
                help=f'template language (default: {DEFAULT_LANGUAGE_NAME})',
            )
        if command == 'test':
            subparser.add_argument(
                'part',
                nargs='?',
                type=int,
                choices=PART_NUMBERS,
                help='test only this part (default: both)',
            )
    return parser


def main() -> None:
    arguments = build_argument_parser().parse_args()
    try:
        puzzle_day = PuzzleDay(arguments.year, arguments.day)
        match arguments.command:
            case 'new':
                create_day_from_template(puzzle_day, LANGUAGES[arguments.lang])
            case 'fetch':
                fetch_input(puzzle_day)
            case 'run':
                sys.exit(run_solution(puzzle_day))
            case 'test':
                sys.exit(run_tests(puzzle_day, arguments.part))
            case _:
                raise AssertionError(f'Unhandled command: {arguments.command}')
    except AocError as error:
        sys.exit(f'Error: {error}')


if __name__ == '__main__':
    main()
