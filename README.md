# maze-shortest-py

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/oxrhein/maze-shortest-py/rank.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/oxrhein/maze-shortest-py/reward.svg)](https://make.fun/c/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python maze shortest-path solver: reads the mazes in
`/input/<id>.in` (blank-line separated) and writes one shortest-path
length (or `-1`) per maze to `/output/<id>.out`. Python 3.13,
standard library only, single file `main.py`.

## Algorithm

Hybrid of the two searches that win on opposite maze shapes:

- **Whole-grid bitset BFS** — the maze bytes translate to a `0`/`1`
  string (the newline between rows becomes a `0` pad bit, so shifts
  never wrap) read as one Python int; each BFS level is four big-int
  shifts/ors plus AND/XOR against the unvisited mask. Fastest when
  the frontier is wide: open grids, lattices, sparse random walls.
- **Flat level-by-level BFS** over a wall-padded byte grid
  (neighbours `±1`/`±W`, no bounds checks, visited cells zeroed in
  place). Fastest when the frontier is narrow: serpentine corridors
  and perfect mazes, where bitset BFS would pay
  `path_length × grid_size` and time out.

The solver starts bitset and abandons to the flat BFS if the frontier
is still narrow after 48/160/320 levels (thresholds scale with grid
size), bounding wasted work on corridor mazes to a few milliseconds
while open grids — whose frontier grows past every threshold — never
switch. Very wide grids with a long Manhattan distance go straight
to the flat BFS.

## Local benchmarks (Python 3.12, best of 3; grader runs 3.13)

| maze | time | answer |
| --- | ---: | ---: |
| open 550×550 (~300k cells) | 49.9 ms | 1098 |
| open 1900×168 | 71.8 ms | 2066 |
| open 168×1900 | 79.5 ms | 2066 |
| random walls 12% 550×550 | 50.0 ms | 1098 |
| random walls 30% 550×550 | 53.2 ms | 1106 |
| perfect maze 549×549 | 38.5 ms | 28988 |
| serpentine 400×400 | 36.1 ms | 80599 |
| lattice 550×550 | 50.3 ms | 1098 |
| wall-line no-path 550×550 | 33.8 ms | -1 |
| kit practice test (6 mazes) | 35.7 ms solve-only | matches reference |

On a 28-maze synthetic suite mimicking the brief's categories the
hybrid totalled 1.20 s vs 1.35 s for flat BFS alone and 1.74 s for
bidirectional BFS. All three kit examples match the reference output
exactly, and 4,000 fuzzed small mazes (including 1×N, N×1, edge
S/E, no wall border) match a naive BFS oracle.
