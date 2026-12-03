// Runs a C++ day: reads the input from stdin, calls part1/part2 from the solution file and prints
// each answer with its run time. A part that returns -1 shows as not solved yet.
// The solution includes <bits/stdc++.h> itself, before this header: GCC only uses a precompiled
// header when it is the first include of the file, not when included from another header.
// aoc.py builds with -I runners; by hand, from the repo root:
//   g++-15 -std=c++17 -O2 -Wall -Wextra -Wshadow -Wconversion -I runners
//       2026/day01/solution.cpp -o solution
//   ./solution < 2026/day01/input.txt
#pragma once

#include <bits/stdc++.h>

using namespace std;
using ll = long long;

const ll NOT_SOLVED_YET = -1;

ll part1(const string& text);
ll part2(const string& text);

inline vector<string> split_lines(const string& text) {
    vector<string> lines;
    istringstream stream(text);
    for (string line; getline(stream, line);) lines.push_back(line);
    return lines;
}

template <class F>
void print_part_answer_with_run_time(const string& label, F solve_part, const string& text) {
    auto start = chrono::steady_clock::now();
    ll answer = solve_part(text);
    double ms = chrono::duration<double, milli>(chrono::steady_clock::now() - start).count();
    if (answer == NOT_SOLVED_YET) {
        cout << label << ": not solved yet\n";
        return;
    }
    cout << label << ": " << answer << "  (" << fixed << setprecision(1) << ms << " ms)\n";
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text(istreambuf_iterator<char>(cin), {});
    print_part_answer_with_run_time("Part 1", part1, text);
    print_part_answer_with_run_time("Part 2", part2, text);
}
