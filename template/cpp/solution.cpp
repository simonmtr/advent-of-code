#include <bits/stdc++.h>

using namespace std;
using ll = long long;

// Run: python aoc.py run YEAR DAY [--example]   (builds, then pipes the input to stdin)
// By hand: g++-15 -std=c++17 -O2 -Wall -Wextra -Wshadow -Wconversion solution.cpp -o solution
//          ./solution < input.txt
// Same compiler and flags as problems/template.cpp in simonmtr/competitive-programming.

vector<string> parse(const string& text) {
    vector<string> lines;
    istringstream stream(text);
    for (string line; getline(stream, line);) lines.push_back(line);
    return lines;
}

ll part1([[maybe_unused]] const string& text) {
    [[maybe_unused]] auto lines = parse(text);
    return -1;  // not solved yet
}

ll part2([[maybe_unused]] const string& text) {
    [[maybe_unused]] auto lines = parse(text);
    return -1;  // not solved yet
}

template <class F>
void print_part_answer_with_run_time(const string& label, F solve_part, const string& text) {
    auto start = chrono::steady_clock::now();
    auto answer = solve_part(text);
    double ms = chrono::duration<double, milli>(chrono::steady_clock::now() - start).count();
    cout << label << ": " << answer << "  (" << fixed << setprecision(1) << ms << " ms)\n";
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string text(istreambuf_iterator<char>(cin), {});
    print_part_answer_with_run_time("Part 1", part1, text);
    print_part_answer_with_run_time("Part 2", part2, text);
}
