[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/FOX0740/makefun-set-cover-python-1226/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/FOX0740/makefun-set-cover-python-1226/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover Benchmark (Python)

Exact minimum set cover in pure Python (standard library only).
Subsets are 40-bit masks. Per instance: drop empty/duplicate/dominated
subsets, take essential subsets, split into connected components,
then close the gap between a lower bound and a greedy upper bound
with an exact decision search. The search branches on the uncovered
element covered by the fewest available subsets, with earlier branch
subsets excluded in later branches so the branches partition the
covers; dominated branches are dropped. Pruning: remaining elements
over the largest subset, an element packing bound, and a largest
available subset check. Coverage counts are packed one byte per
element into a big integer and maintained incrementally.

## Tests

- All 4 public examples exact, including the 61-instance practice
  batch and the 60-instance large batch.
- 306 randomized small instances plus edge cases (empty subsets,
  impossible instances, whole-universe subset) checked against brute
  force enumeration.

Bounty: https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918
