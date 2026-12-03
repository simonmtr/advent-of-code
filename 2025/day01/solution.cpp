#include "cpp_runner.h"
#include <bits/stdc++.h>

ll part1([[maybe_unused]] const string &text) {
  [[maybe_unused]] auto lines = split_lines(text);
  int start = 50;
  ll res = 0;
  for (auto line : lines) {
    char dir = line[0];
    int mul = 1;
    if (dir == 'L') {
      mul = -1;
    }
    int count = std::stoi(line.substr(1, line.length()));
    start += (count * mul);
    if (abs(start) % 100 == 0) {
      res++;
    }
  }
  return res;
}

ll part2([[maybe_unused]] const string &text) {
  [[maybe_unused]] auto lines = split_lines(text);
  return NOT_SOLVED_YET;
}
