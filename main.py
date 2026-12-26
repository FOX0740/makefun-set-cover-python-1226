"""Exact minimum set cover benchmark solver, tuned for speed.

Per instance: drop empty/duplicate/dominated subsets, take essential
subsets (an element covered by only one subset forces it), split into
connected components, then close the gap between a lower bound and a
greedy upper bound with an exact decision search. The search branches
on the uncovered element covered by the fewest available subsets; the
branch that takes the i-th such subset excludes the earlier ones, so
the branches partition the covers. Pruning bounds: remaining elements
over the largest subset, a packing bound (elements no two of which
share a subset), and a check that some available subset is large
enough for the elements left. Only the minimum count is written, one
per instance.
"""

import os


def solve_component(rem, masks):
    """Exact minimum number of `masks` (subsets of `rem`) covering rem."""
    if rem == 0:
        return 0
    # Greedy upper bound, then drop redundant picks.
    chosen = []
    left = rem
    pool = list(range(len(masks)))
    while left:
        best = max(pool, key=lambda i: (masks[i] & left).bit_count())
        chosen.append(best)
        pool.remove(best)
        left &= ~masks[best]
    for i in list(chosen):
        rest = 0
        for other in chosen:
            if other is not i:
                rest |= masks[other]
        if rest & rem == rem:
            chosen.remove(i)
    upper = len(chosen)

    elems = []
    x = rem
    while x:
        bit = x & -x
        elems.append(bit.bit_length() - 1)
        x ^= bit
    elem_masks = {e: [i for i, m in enumerate(masks) if m >> e & 1]
                  for e in elems}
    conflict = {}
    for e in elems:
        union = 0
        for i in elem_masks[e]:
            union |= masks[i]
        conflict[e] = union
    order = sorted(elems, key=lambda e: (conflict[e] & rem).bit_count())
    order_pairs = [(1 << e, conflict[e]) for e in order]
    sizes = [m.bit_count() for m in masks]
    max_size = max(sizes)
    by_size = sorted(range(len(masks)), key=lambda i: -sizes[i])

    def packing(r, limit=99):
        blocked = 0
        bound = 0
        for bit, conf in order_pairs:
            if r & bit and not blocked & bit:
                bound += 1
                if bound > limit:
                    return bound
                blocked |= conf
        return bound

    bound = max(-(-rem.bit_count() // max_size), packing(rem))
    if bound >= upper:
        return upper

    # Coverage counts packed one byte per element into a big integer,
    # maintained incrementally as subsets are taken or excluded.
    expanded = []
    for m in masks:
        value = 0
        x = m
        while x:
            bit = x & -x
            value += 1 << (8 * (bit.bit_length() - 1))
            x ^= bit
        expanded.append(value)
    counts0 = sum(expanded)
    avail0 = (1 << len(masks)) - 1
    memo = {}

    def can(r, k, avail, counts, pval):
        if r == 0:
            return True
        if k == 0:
            return False
        key = (r, avail)
        failed = memo.get(key, -1)
        if k <= failed:
            return False
        pc = r.bit_count()
        pv = pval
        if pv > k:
            pv = packing(r, k)
        if pc > k * max_size or pv > k:
            if k > failed:
                memo[key] = k
            return False
        # Some available subset must cover at least ceil(pc / k) of r.
        need = -(-pc // k)
        large_enough = False
        for i in by_size:
            if sizes[i] < need:
                break
            if avail >> i & 1 and (masks[i] & r).bit_count() >= need:
                large_enough = True
                break
        if not large_enough:
            if k > memo.get(key, -1):
                memo[key] = k
            return False
        if k == 1:
            ok = any(avail >> i & 1 and masks[i] & r == r for i in by_size)
            if not ok and k > memo.get(key, -1):
                memo[key] = k
            return ok
        # Branch on the uncovered element with the fewest covering
        # available subsets.
        count_bytes = counts.to_bytes(40, "little")
        best_e = -1
        best_c = 1000
        for e in elems:
            if not r >> e & 1:
                continue
            c = count_bytes[e]
            if c < best_c:
                best_c = c
                best_e = e
                if c <= 1:
                    break
        if best_c == 0:
            if k > memo.get(key, -1):
                memo[key] = k
            return False
        branches = [i for i in elem_masks[best_e] if avail >> i & 1]
        branches.sort(key=lambda i: (masks[i] & r).bit_count(),
                      reverse=True)
        # Drop branches dominated by an earlier branch: a cover whose
        # first taken subset for this element is dominated can swap in
        # the dominating subset and is counted in the earlier branch.
        kept = []
        kept_cov = []
        for i in branches:
            cov = masks[i] & r
            if any(cov & ~c == 0 for c in kept_cov):
                continue
            kept.append(i)
            kept_cov.append(cov)
        excluded = 0
        excluded_counts = 0
        for i in kept:
            if can(r & ~masks[i], k - 1, avail & ~excluded & ~(1 << i),
                   counts - excluded_counts - expanded[i], pv):
                return True
            excluded |= 1 << i
            excluded_counts += expanded[i]
        if k > memo.get(key, -1):
            memo[key] = k
        return False

    for k in range(bound, upper):
        if can(rem, k, avail0, counts0, 99):
            return k
    return upper


def solve_instance(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Dedupe, drop empty and dominated subsets (largest first).
    masks = sorted({m for m in masks if m},
                   key=lambda m: m.bit_count(), reverse=True)
    kept = []
    for m in masks:
        if not any(m & ~k == 0 for k in kept):
            kept.append(m)
    masks = kept

    answer = 0
    rem = full
    # Essential subsets: an element in exactly one subset forces it.
    while rem:
        counts = {}
        sole = {}
        for m in masks:
            x = m & rem
            while x:
                bit = x & -x
                e = bit.bit_length() - 1
                x ^= bit
                counts[e] = counts.get(e, 0) + 1
                sole[e] = m
        forced = None
        x = rem
        while x:
            bit = x & -x
            e = bit.bit_length() - 1
            x ^= bit
            if counts.get(e, 0) == 1:
                forced = sole[e]
                break
        if forced is None:
            break
        answer += 1
        rem &= ~forced
        masks = [m & rem for m in masks if m & rem and m is not forced]
        masks = sorted({m for m in masks if m},
                       key=lambda m: m.bit_count(), reverse=True)
        kept = []
        for m in masks:
            if not any(m & ~k == 0 for k in kept):
                kept.append(m)
        masks = kept
    if rem == 0:
        return answer

    # Split into connected components (elements linked by a subset).
    parent = {}

    def find(e):
        root = e
        while parent[root] != root:
            root = parent[root]
        while parent[e] != root:
            parent[e], e = root, parent[e]
        return root

    x = rem
    while x:
        bit = x & -x
        e = bit.bit_length() - 1
        x ^= bit
        parent[e] = e
    for m in masks:
        first = None
        x = m
        while x:
            bit = x & -x
            e = bit.bit_length() - 1
            x ^= bit
            if first is None:
                first = e
            else:
                ra, rb = find(first), find(e)
                if ra != rb:
                    parent[ra] = rb
    components = {}
    for e in parent:
        root = find(e)
        components[root] = components.get(root, 0) | (1 << e)
    if len(components) == 1:
        return answer + solve_component(rem, masks)
    for comp_rem in components.values():
        comp_masks = [m & comp_rem for m in masks if m & comp_rem]
        # Dedupe/dominance within the component.
        comp_masks = sorted({m for m in comp_masks if m},
                            key=lambda m: m.bit_count(), reverse=True)
        kept = []
        for m in comp_masks:
            if not any(m & ~k == 0 for k in kept):
                kept.append(m)
        answer += solve_component(comp_rem, kept)
    return answer


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    pos = 1
    answers = []
    for _ in range(numbers[0]):
        universe = numbers[pos]
        count = numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            k = numbers[pos]
            pos += 1
            mask = 0
            for element in numbers[pos:pos + k]:
                mask |= 1 << element
            pos += k
            masks.append(mask)
        answers.append(str(solve_instance(universe, masks)))
    with open(os.path.join(output_dir, name.replace(".in", ".out")),
              "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
