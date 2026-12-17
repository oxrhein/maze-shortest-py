"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Strategy, chosen from local benchmarks against the shapes the brief
describes (open grids, random walls, perfect/looped mazes, serpentine
long corridors, no-path walls):

* Whole-grid bitset BFS: the maze bytes are translated to a '0'/'1'
  string (the newline between rows becomes a 0 pad bit, so horizontal
  shifts can never wrap into the next row) and read as one Python int.
  Each BFS level is four big-int shifts/ors plus an AND/XOR against the
  still-unvisited mask.  This is the fastest option whenever the BFS
  frontier is wide (open grids, lattices, sparse random walls), but its
  cost grows with path_length * grid_size, so it times out on
  serpentine corridors and perfect mazes where the frontier is a
  handful of cells wide for tens of thousands of levels.
* Flat level-by-level BFS over a padded byte grid (neighbours are
  +-1 / +-W with no bounds checks; visited cells are zeroed in place).
  This is the fastest option for narrow-frontier mazes.

The solver starts with the bitset search and abandons it for the flat
BFS if the frontier is still narrow after 48 / 160 / 320 levels
(thresholds scale with grid size), which bounds the wasted bitset work
on corridor-like mazes to a few milliseconds while never abandoning
open grids, whose frontier grows past every threshold.  Very wide
grids with a long Manhattan distance go straight to the flat BFS,
where the bitset's per-level cost stops paying off.
"""

import os

# Maze bytes -> bit string: '#' and the row-separating newline are 0,
# '.', 'S' and 'E' are 1.  The newline's 0 bit pads each row to width
# C + 1, which is exactly the stride used for vertical shifts.
_BITS = bytes.maketrans(b"#\n.SE", b"00111")
# Maze bytes -> flat grid: walls and newlines become 0 (blocked /
# visited), every open cell stays a truthy byte.
_GRID = bytes.maketrans(b"#\n", b"\0\0")


def flat_bfs(chunk, width, start, goal):
    """Level-by-level BFS on a wall-padded byte grid."""
    grid = bytearray(b"\0" * width + chunk.translate(_GRID) + b"\0" * width)
    start += width
    goal += width
    grid[start] = 0
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        append = nxt.append
        for cell in frontier:
            nb = cell - 1
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell + 1
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell - width
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell + width
            if grid[nb]:
                grid[nb] = 0
                append(nb)
        if not grid[goal]:
            return depth
        frontier = nxt
    return -1


def solve(chunk):
    """Shortest S->E path length in one maze (bytes, rows joined by LF)."""
    nl = chunk.find(b"\n")
    cols = len(chunk) if nl < 0 else nl
    width = cols + 1  # row stride including the pad cell/bit
    start = chunk.find(b"S")
    goal = chunk.find(b"E")
    sr, sc = divmod(start, width)
    gr, gc = divmod(goal, width)
    manhattan = abs(sr - gr) + abs(sc - gc)
    if manhattan == 1:
        return 1
    size = len(chunk)

    # Wide grid + long trip: bitset levels cost more than they save.
    if size > 100000 and manhattan > 1500 and cols > size // width:
        return flat_bfs(chunk, width, start, goal)

    remaining = int(chunk.translate(_BITS), 2)
    frontier = 1 << (size - 1 - start)
    target = 1 << (size - 1 - goal)
    remaining ^= frontier
    # Frontier-width floors at the three abandonment checks.  Open
    # grids pass easily (width ~ depth); corridors and perfect mazes
    # sit at width ~1 and are handed to the flat BFS almost at once.
    floor48 = max(6, min(28, size // 12000))
    floor160 = max(10, min(60, size // 6000))
    floor320 = max(12, min(80, size // 4000))
    depth = 0
    while frontier:
        depth += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & remaining
        if frontier & target:
            return depth
        remaining ^= frontier
        if depth == 48:
            if frontier.bit_count() < floor48:
                return flat_bfs(chunk, width, start, goal)
        elif depth == 160:
            if depth < manhattan + 128 and frontier.bit_count() < floor160:
                return flat_bfs(chunk, width, start, goal)
        elif depth == 320:
            if depth < manhattan + 128 and frontier.bit_count() < floor320:
                return flat_bfs(chunk, width, start, goal)
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    if not names:
        names = os.listdir(in_dir)
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
