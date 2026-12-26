#!/usr/bin/env python3
"""Exact Exact Cover: lexicographically smallest sorted row-index list.

Method: build the answer row by row in increasing index order.  A
column-first (MRV) bitmask search first finds one exact cover (the
witness).  Then, for each row in order: if the row is in the witness,
include it for free; otherwise include it iff a search finds a cover
extending the chosen rows through it (that cover becomes the new
witness); if no such cover exists, exclude it (the witness still
works).  Including row i exactly when a completion through it exists
yields the lexicographically smallest list: with the chosen prefix
fixed, any cover whose next row is i beats every cover whose next
row is larger.

Searches work on unique row masks (rows with identical masks are
interchangeable for existence; a mask is usable at lower bound `pos`
iff its last row index is >= pos) and share a dead-state memo: a
covered set proven infeasible at bound `pos` is infeasible at every
larger bound, since fewer masks are usable there.  A parity prune
kills instances whose masks all cover an even number of columns
while an odd number of columns remain uncovered.
"""
import sys, os, glob
from bisect import bisect_left
sys.setrecursionlimit(1000000)


def _read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            return f.read(), None
    ins = sorted(glob.glob('/input/*.in'))
    if len(ins) == 1:
        path = ins[0]
        with open(path, 'r') as f:
            data = f.read()
        stem = os.path.splitext(os.path.basename(path))[0]
        return data, '/output/' + stem + '.out'
    return sys.stdin.read(), None


def _emit(text, out_path):
    if out_path is not None:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


def solve_one(rows, R, C):
    masks = []
    for cols in rows:
        m = 0
        for c in cols:
            if 0 <= c < C:
                m |= 1 << c
        masks.append(m)
    full = (1 << C) - 1
    if full == 0:
        return ''
    # Unique masks: mask -> sorted row indices having that mask.
    mask_rows = {}
    for i, m in enumerate(masks):
        if m:
            if m in mask_rows:
                mask_rows[m].append(i)
            else:
                mask_rows[m] = [i]
    # col -> list of (last_idx, mask) for unique masks covering it
    col_uniq = [[] for _ in range(C)]
    for m, idxs in mask_rows.items():
        li = idxs[-1]
        mm = m
        while mm:
            lsb = mm & -mm
            col_uniq[lsb.bit_length() - 1].append((li, m))
            mm ^= lsb
    for c in range(C):
        if not col_uniq[c]:
            return '-1'
    # Parity prune: if every usable mask covers an even number of
    # columns, the uncovered set must have even size at every step.
    all_even = all((m.bit_count() & 1) == 0 for m in mask_rows)

    dead = {}  # covered -> smallest bound at which it proved infeasible

    def search(pos, covered):
        """Return a witness {mask: row index} covering `full & ~covered`
        with rows >= pos, or None.  Row indices are the smallest ones
        >= pos having each mask."""
        if covered == full:
            return {}
        dp = dead.get(covered)
        if dp is not None and dp <= pos:
            return None
        uncovered = full & ~covered
        if all_even and (uncovered.bit_count() & 1):
            if dp is None or pos < dp:
                dead[covered] = pos
            return None
        # MRV first pass: count usable masks per uncovered column.
        best_col = -1
        best_n = 99
        mm = uncovered
        while mm:
            lsb = mm & -mm
            c = lsb.bit_length() - 1
            mm ^= lsb
            n = 0
            for li, rm in col_uniq[c]:
                if li >= pos and not (rm & covered):
                    n += 1
            if n == 0:
                if dp is None or pos < dp:
                    dead[covered] = pos
                return None
            if n < best_n:
                best_n = n
                best_col = c
                if n == 1:
                    # Forced column: branching on it first loses
                    # nothing (a dead column, if any, is caught in
                    # the child call), so stop scanning here.
                    break
        # Second pass: branch on the chosen column's usable masks.
        for li, rm in col_uniq[best_col]:
            if li >= pos and not (rm & covered):
                sub = search(pos, covered | rm)
                if sub is not None:
                    idxs = mask_rows[rm]
                    sub[rm] = idxs[bisect_left(idxs, pos)]
                    return sub
        if dp is None or pos < dp:
            dead[covered] = pos
        return None

    witness = search(0, 0)
    if witness is None:
        return '-1'
    chosen = []
    covered = 0
    for i in range(R):
        if covered == full:
            break
        m = masks[i]
        if not m or (m & covered):
            continue
        if witness.get(m) == i:
            chosen.append(i)
            covered |= m
            continue
        sub = search(i + 1, covered | m)
        if sub is not None:
            chosen.append(i)
            covered |= m
            witness = sub
    if covered == full:
        return ' '.join(map(str, chosen))
    return '-1'


def solve(data):
    lines = data.split('\n')
    p = 0
    n = len(lines)
    while p < n and not lines[p].strip():
        p += 1
    if p >= n:
        return ''
    t = int(lines[p].strip())
    p += 1
    out = []
    for _ in range(t):
        while p < n and not lines[p].strip():
            p += 1
        R, C = map(int, lines[p].split())
        p += 1
        rows = []
        for _ in range(R):
            if p < n:
                rows.append(list(map(int, lines[p].split())))
                p += 1
            else:
                rows.append([])
        out.append(solve_one(rows, R, C))
    return '\n'.join(out) + ('\n' if out else '')


def main():
    data, out_path = _read_input()
    _emit(solve(data), out_path)


if __name__ == '__main__':
    main()
