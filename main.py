#!/usr/bin/env python3
"""Set Cover Blitz: exact minimum set cover, least CPU.

Reads a batch of exact Set Cover instances and writes, one integer per
line, the minimum number of subsets needed to cover all elements
{0..U-1} (-1 if impossible). Python 3 standard library only, no network.

I/O contract:
  * If MAKEFUN_INPUT_DIR (fallback /input) contains a .in file, read the
    single .in file, write same basename .out to MAKEFUN_OUTPUT_DIR
    (fallback /output), exit 0.
  * Otherwise fall back to stdin -> stdout.
"""
import os
import sys


def parse_ints(data):
    ints = []
    num = 0
    sign = 1
    in_num = False
    for b in data:
        if 48 <= b <= 57:
            num = num * 10 + (b - 48)
            in_num = True
        else:
            if in_num:
                ints.append(sign * num)
                num = 0
                sign = 1
                in_num = False
    if in_num:
        ints.append(sign * num)
    return ints


def solve(data):
    ints = parse_ints(data)
    out = []
    pos = 0
    n = len(ints)
    if pos >= n:
        return ""
    T = ints[pos]
    pos += 1
    for _ in range(T):
        U = ints[pos]
        M = ints[pos + 1]
        pos += 2
        masks = []
        full = (1 << U) - 1
        for _ in range(M):
            k = ints[pos]
            pos += 1
            m = 0
            for _ in range(k):
                e = ints[pos]
                pos += 1
                if 0 <= e < U:
                    m |= 1 << e
            masks.append(m)
        out.append(str(solve_case(U, masks, full)))
    return "\n".join(out) + "\n"


def solve_case(U, masks, full):
    # Drop duplicate subsets.
    uniq = []
    seen = set()
    for m in masks:
        if m not in seen:
            seen.add(m)
            uniq.append(m)
    # Drop dominated subsets: if A subseteq B, A is never needed in a
    # minimum cover (B covers at least what A covers for the same cost).
    keep = []
    n = len(uniq)
    for i in range(n):
        A = uniq[i]
        dominated = False
        for j in range(n):
            if i == j:
                continue
            B = uniq[j]
            if A | B == B:
                dominated = True
                break
        if not dominated:
            keep.append(A)

    union = 0
    for m in keep:
        union |= m
    if union != full:
        return -1

    # Element -> indices of kept sets covering it.
    cover = [[] for _ in range(U)]
    for idx, m in enumerate(keep):
        mm = m
        while mm:
            lsb = mm & -mm
            cover[lsb.bit_length() - 1].append(idx)
            mm ^= lsb

    max_size = max(m.bit_count() for m in keep)
    lb = (U + max_size - 1) // max_size

    # Greedy upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best_cov = 0
        best = 0
        for i, m in enumerate(keep):
            c = (m & uncovered).bit_count()
            if c > best_cov:
                best_cov = c
                best = i
        if best_cov == 0:
            break
        uncovered &= ~keep[best]
        ub += 1

    all_sets = keep

    def packing(mask):
        # Greedy maximal packing: elements pairwise not co-covered by any
        # single set. Each needs a distinct set, so this is a lower bound.
        pc = 0
        temp = mask
        while temp:
            lsb = temp & -temp
            e = lsb.bit_length() - 1
            pc += 1
            cu = 0
            for idx in cover[e]:
                cu |= all_sets[idx]
            temp &= ~cu
        return pc

    failed = {}

    def search(mask, d):
        if mask == 0:
            return True
        if d == 0:
            return False
        key = (mask, d)
        if key in failed:
            return False
        # Essential-element forcing: an element covered by exactly one set
        # forces that set into every cover.
        while True:
            forced = -1
            temp = mask
            while temp:
                lsb = temp & -temp
                e = lsb.bit_length() - 1
                if len(cover[e]) == 1:
                    forced = e
                    break
                temp ^= lsb
            if forced == -1:
                break
            mask &= ~all_sets[cover[forced][0]]
            d -= 1
            if mask == 0:
                return True
            if d == 0:
                return False
        key = (mask, d)
        if key in failed:
            return False
        # Coverage lower-bound prune.
        pc = mask.bit_count()
        best_cov = 0
        for m in all_sets:
            c = (m & mask).bit_count()
            if c > best_cov:
                best_cov = c
                if best_cov == pc:
                    break
        if best_cov == 0 or (pc + best_cov - 1) // best_cov > d:
            failed[key] = True
            return False
        # Packing lower-bound prune.
        if packing(mask) > d:
            failed[key] = True
            return False
        # MRV: uncovered element with the fewest covering sets.
        mrv_e = -1
        mrv_cnt = 1 << 30
        temp = mask
        while temp:
            lsb = temp & -temp
            e = lsb.bit_length() - 1
            cnt = len(cover[e])
            if cnt < mrv_cnt:
                mrv_cnt = cnt
                mrv_e = e
                if cnt == 1:
                    break
            temp ^= lsb
        # Branch on covering sets ordered by new coverage descending.
        cand = cover[mrv_e]
        cand.sort(key=lambda idx: (all_sets[idx] & mask).bit_count(), reverse=True)
        for idx in cand:
            if search(mask & ~all_sets[idx], d - 1):
                return True
        failed[key] = True
        return False

    sys.setrecursionlimit(10000)
    for d in range(lb, ub + 1):
        if search(full, d):
            return d
    return ub


def run_file_mode():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = [e for e in os.listdir(in_dir) if e.endswith('.in')]
    except OSError:
        names = []
    if not names:
        return False
    name = sorted(names)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
        f.write(result)
    return True


def main():
    if not run_file_mode():
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == '__main__':
    main()
