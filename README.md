# hubreach-fastpaths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/sadiomonro-boop/hubreach-fastpaths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/sadiomonro-boop/hubreach-fastpaths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

One packed-integer Dijkstra per map answers, for up to 32 directed road
networks at a time, how many nodes are reachable from the nearest dispatch
hub and the sum of their shortest distances — in pure Python 3.13, standard
library only, built for speed on every run.

## How it works

Each map gets a single multi-source Dijkstra search seeded with all of its
hubs at distance 0 (never one search per hub). The whole input file becomes
a flat list of integers in one C-level pass, each map's road triples are
split into start/target/weight columns with strided slices, and every road
is stored as one packed integer, `(target << 20) | weight`, in a per-node
list. Self-loops are dropped while building because non-negative weights
mean they can never improve a distance.

Heap entries are packed integers too, `(distance << 13) | node`, pushed and
popped through the C `_heapq` module — importing the pure-Python `heapq`
wrapper would cost compile time on every run in the read-only sandbox.
Stale heap entries are skipped against the distance table, the reachable
count and distance sum accumulate as each node settles, and the search
stops the moment every node has settled instead of draining the heap.
Distances past 2^32 and sums past 10^13 stay exact in Python integers.

Variants measured on the public practice example before settling on this
design: tuple adjacency with tuple heap entries, packed adjacency built by
index arithmetic, a settled-node bytearray, and an `array('q')` distance
table. The packed design with strided-slice construction was fastest.

## Run it

```sh
python3 -P -s main.py
```

The program reads the only file in `/input` (or `$MAKEFUN_INPUT_DIR`) and
writes the matching `<id>.out` in `/output` (or `$MAKEFUN_OUTPUT_DIR`),
one `<reachable_count> <sum_of_shortest_distances>` line per map. For
local testing, two optional arguments give explicit input/output paths:
`python3 -P -s main.py practice.in practice.out`.

Validated against all three public examples plus generated stress cases —
largest-size maps, dense parallel roads, zero weights, self-loops,
unreachable parts, `M = 0`, every node a hub, and a chain whose distances
pass 2^32 — each cross-checked against an independent reference
implementation.

---

<sub>Entered on [make.fun](https://make.fun/?ref=kpeyh02w&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
