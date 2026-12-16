"""Fastest multi-source shortest paths for batches of road-network maps.

Each test file holds T directed maps.  For every map we run one Dijkstra
search seeded with all of its dispatch hubs at distance 0, then report how
many nodes are reachable from the nearest hub and the sum of their shortest
distances.

Speed choices, all measured rather than guessed:

* The whole input is converted to integers in one C-level pass
  (``bytes.split`` plus ``map(int, ...)``); no line-by-line parsing.
  Each map's flat road triples are then split into start/target/weight
  columns with strided slices, which measured faster than walking the
  flat list with index arithmetic.
* A road is stored as one packed integer, ``(target << 20) | weight``
  (weights are at most 1,000,000, which fits in 20 bits), in a per-node
  list.  Self-loops are dropped while building: with non-negative weights
  they can never improve a distance.
* Heap entries are also single packed integers, ``(distance << 13) | node``
  (node ids stay below 8192), pushed and popped through the C ``_heapq``
  module.  Importing the pure-Python ``heapq`` wrapper would cost compile
  time on every run in the read-only sandbox, so it is never imported.
* Stale heap entries are skipped by comparing against the settled distance
  table, and the reachable count and distance sum are accumulated at the
  moment a node settles, so no second pass over the table is needed.
* The search stops as soon as every node has settled instead of draining
  stale entries from the heap.

Distances may exceed 2**32 and sums may exceed 10**13; Python's exact
integers carry both without any special casing.

The graders place the single input file in ``/input`` (or in the directory
named by ``MAKEFUN_INPUT_DIR``) and expect ``<id>.out`` in ``/output`` (or
``MAKEFUN_OUTPUT_DIR``).  Two optional command-line arguments override those
paths with explicit input/output files, which is handy for local testing
and costs nothing when they are absent.
"""

from os import environ, listdir
from sys import argv

from _heapq import heapify, heappop, heappush

# Larger than any real distance: at most 4999 roads of 1e6 on a simple path.
UNREACHED = 1 << 62


def solve(data):
    """Return the answer text for one test file's raw bytes."""
    numbers = list(map(int, data.split()))
    pos = 1
    lines = []
    for _ in range(numbers[0]):
        nodes = numbers[pos]
        roads = numbers[pos + 1]
        hub_count = numbers[pos + 2]
        pos += 3
        hubs = numbers[pos:pos + hub_count]
        pos += hub_count

        adjacency = [[] for _ in range(nodes)]
        end = pos + 3 * roads
        # Strided slices split the flat road triples into three columns at
        # C speed; zipping them beats indexing arithmetic in the loop.
        for start, target, weight in zip(
            numbers[pos:end:3], numbers[pos + 1:end:3], numbers[pos + 2:end:3]
        ):
            if start != target:
                adjacency[start].append((target << 20) | weight)
        pos = end

        dist = [UNREACHED] * nodes
        heap = []
        for hub in hubs:
            dist[hub] = 0
            heap.append(hub)
        heapify(heap)

        reachable = 0
        total = 0
        pop = heappop
        push = heappush
        while heap:
            key = pop(heap)
            node = key & 8191
            settled = key >> 13
            if settled != dist[node]:
                continue
            reachable += 1
            total += settled
            if reachable == nodes:
                break
            for road in adjacency[node]:
                target = road >> 20
                candidate = settled + (road & 1048575)
                if candidate < dist[target]:
                    dist[target] = candidate
                    push(heap, (candidate << 13) | target)
        lines.append(f"{reachable} {total}")
    return "\n".join(lines) + "\n"


def main():
    if len(argv) > 2:
        source, destination = argv[1], argv[2]
    else:
        input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
        output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        name = listdir(input_dir)[0]
        stem = name[:-3] if name.endswith(".in") else name
        source = input_dir + "/" + name
        destination = output_dir + "/" + stem + ".out"
    with open(source, "rb") as handle:
        answer = solve(handle.read())
    with open(destination, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
