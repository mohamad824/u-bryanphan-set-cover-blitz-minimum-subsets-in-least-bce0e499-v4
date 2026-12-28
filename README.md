# u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/mohamad824/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499-v4/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/mohamad824/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499-v4/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Description

Exact minimum Set Cover solver for the "Set Cover Blitz: Minimum Subsets in Least CPU" bounty. Given a batch of Set Cover instances over elements {0..U-1}, it outputs the minimum number of subsets needed to cover every element, or -1 if coverage is impossible. One integer per line.

Python 3 standard library only, no network, single `main.py`.

## Algorithm

- Fast integer parsing from input bytes; subsets as Python bitmasks (U <= 40).
- Drop duplicate and dominated subsets (A subseteq B is never needed).
- Immediate -1 when the union of subsets != full universe.
- Greedy upper bound; iterative-deepening decision search from the
  lower bound ceil(U / max_set_size).
- Branch on the uncovered element with fewest covering sets (MRV),
  covering sets ordered by new coverage descending.
- Prunes: ceil(uncovered / max new coverage), greedy packing lower bound,
  memoisation of failed (uncovered_mask, remaining_depth).
- Essential-element forcing (element covered by exactly one set).

## How to run

```bash
python3 main.py < sample.txt
```

File mode (grader contract):

```bash
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

Reads the single `.in` file in the input dir and writes the same basename
`.out` to the output dir, then exits 0. Falls back to stdin/stdout when no
input file exists.

Sample:

```text
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
```

Expected output:

```text
2
-1
```
