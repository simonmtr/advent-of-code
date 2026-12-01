"""Helper CLI for Advent of Code: create a day from a template, fetch its input, run and test it.

Usage:
    python aoc.py new YEAR DAY [--lang {python,cpp}]
    python aoc.py fetch YEAR DAY
    python aoc.py run YEAR DAY [--example [1|2]]
    python aoc.py test YEAR DAY

`run` and `test` find the day's language from its solution file. `test` checks each part on its own
example: part N runs on exampleN.txt and its answer is compared with expectedN.txt. Part 2 falls
back to example1.txt when example2.txt is empty, since both parts usually share the example.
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
SESSION_FILE_PATH = Path.home() / '.config' / 'advent-of-code' / 'session'
SESSION_ENVIRONMENT_VARIABLE = 'AOC_SESSION'
USER_AGENT = 'github.com/simonmtr/advent-of-code by 12691887+simonmtr@users.noreply.github.com'
PUZZLE_UNLOCK_TIME_ZONE = ZoneInfo('America/New_York')
FIRST_YEAR = 2015
FIRST_YEAR_WITH_TWELVE_DAYS = 2025
REQUEST_TIMEOUT_SECONDS = 30
CXX_ENVIRONMENT_VARIABLE = 'AOC_CXX'
DEFAULT_CXX = 'g++-15'
CXX_FLAGS = ('-std=c++17', '-O2', '-Wall', '-Wextra', '-Wshadow', '-Wconversion')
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
    return [compiler, *CXX_FLAGS, str(day_directory / 'solution.cpp'), '-o', str(binary_path)]


LANGUAGES = {
    language.name: language
    for language in (
        Language(
            name='python',
            solution_file_name='solution.py',
            build_command=None,
            run_command=lambda day_directory: [sys.executable, str(day_directory / 'solution.py')],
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


def run_solution_capturing_output(
    language: Language, day_directory: Path, input_path: Path, capture_output: bool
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
            capture_output=capture_output,
            text=True,
            check=False,
        )


def run_solution(puzzle_day: PuzzleDay, example_number: int | None) -> int:
    day_directory = require_day_directory(puzzle_day)
    language = detect_language(day_directory)
    file_name = 'input.txt' if example_number is None else f'example{example_number}.txt'
    build_solution(language, day_directory)
    return run_solution_capturing_output(
        language, day_directory, day_directory / file_name, capture_output=False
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


def example_path_for_part(day_directory: Path, part_number: int) -> Path | None:
    """Part N uses exampleN.txt; part 2 falls back to example1.txt. None if there is no example."""
    candidate_numbers = (part_number, 1) if part_number != 1 else (1,)
    for candidate_number in candidate_numbers:
        example_path = day_directory / f'example{candidate_number}.txt'
        if read_stripped_text(example_path):
            return example_path
    return None


def run_tests(puzzle_day: PuzzleDay) -> int:
    day_directory = require_day_directory(puzzle_day)
    language = detect_language(day_directory)
    build_solution(language, day_directory)

    answers_by_example_path: dict[Path, dict[int, str]] = {}
    failed_count = 0
    for part_number in PART_NUMBERS:
        label = f'Part {part_number}'
        expected_answer = read_stripped_text(day_directory / f'expected{part_number}.txt')
        if not expected_answer:
            print(f'{label}: SKIP (expected{part_number}.txt is empty)')
            continue
        example_path = example_path_for_part(day_directory, part_number)
        if example_path is None:
            failed_count += 1
            empty_names = (
                'example1.txt is' if part_number == 1 else 'example2.txt and example1.txt are'
            )
            print(f'{label}: FAIL (no example: {empty_names} empty)')
            continue
        if example_path not in answers_by_example_path:
            completed = run_solution_capturing_output(
                language, day_directory, example_path, capture_output=True
            )
            if completed.returncode != 0:
                print(completed.stdout, end='')
                print(completed.stderr, end='', file=sys.stderr)
                raise AocError(
                    f'The solution exited with code {completed.returncode} on {example_path.name}.'
                )
            answers_by_example_path[example_path] = parse_part_answers(completed.stdout)
        actual_answer = answers_by_example_path[example_path].get(part_number)
        if actual_answer == expected_answer:
            print(f'{label}: PASS ({actual_answer}, {example_path.name})')
        else:
            failed_count += 1
            print(
                f'{label}: FAIL (expected {expected_answer}, got {actual_answer}, '
                f'{example_path.name})'
            )
    return 1 if failed_count else 0


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='Advent of Code helper.')
    subparsers = parser.add_subparsers(dest='command', required=True)
    for command, help_text in (
        ('new', 'create YEAR/dayDD from a template, then fetch the input if unlocked'),
        ('fetch', 'download the input to YEAR/dayDD/input.txt'),
        ('run', "run the day's solution"),
        ('test', 'check each part on its example against expected1.txt / expected2.txt'),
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
        if command == 'run':
            subparser.add_argument(
                '--example',
                nargs='?',
                const=1,
                type=int,
                choices=PART_NUMBERS,
                metavar='N',
                help='use exampleN.txt instead of input.txt (default N: 1)',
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
                sys.exit(run_solution(puzzle_day, arguments.example))
            case 'test':
                sys.exit(run_tests(puzzle_day))
            case _:
                raise AssertionError(f'Unhandled command: {arguments.command}')
    except AocError as error:
        sys.exit(f'Error: {error}')


if __name__ == '__main__':
    main()
