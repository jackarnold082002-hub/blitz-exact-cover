#!/usr/bin/env python3
"""Exact Exact Cover: lexicographically smallest sorted row-index list.

Rows are decided in increasing index order, include-branch first, so the
first solution found is the lexicographically smallest sorted list.
Pruning: every still-uncovered column must have at least one not-yet-decided
row covering it. Rows covering no columns are never included (including one
could be repeated arbitrarily and cannot help cover anything).
"""
import sys, os, glob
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
    row_mask = []
    for cols in rows:
        m = 0
        for c in cols:
            if 0 <= c < C:
                m |= (1 << c)
        row_mask.append(m)
    full = (1 << C) - 1
    # col -> list of row indices covering it
    col_rows = [[] for _ in range(C)]
    for i, m in enumerate(row_mask):
        mm = m
        while mm:
            lsb = mm & -mm
            col_rows[lsb.bit_length()-1].append(i)
            mm ^= lsb
    chosen = []
    solution = []

    def dfs(i, covered):
        if solution:
            return True
        if covered == full:
            solution.extend(chosen)
            return True
        if i >= R:
            return False
        # prune: every uncovered column needs a covering row with index >= i
        uncovered = full & ~covered
        mm = uncovered
        while mm:
            lsb = mm & -mm
            c = lsb.bit_length() - 1
            ok = False
            for r in col_rows[c]:
                if r >= i and not (row_mask[r] & covered):
                    ok = True; break
            if not ok:
                return False
            mm ^= lsb
        m = row_mask[i]
        # include first (if it does not overlap)
        if m and not (m & covered):
            chosen.append(i)
            if dfs(i + 1, covered | m):
                return True
            chosen.pop()
        # exclude
        return dfs(i + 1, covered)

    if dfs(0, 0):
        return ' '.join(map(str, solution))
    return '-1'

def solve(data):
    lines = [ln for ln in data.splitlines() if ln.strip() != '' or True]
    # parse line-based: T, then per instance 'R C', then R lines (a line may be empty = row covers nothing)
    p = 0
    while p < len(lines) and not lines[p].strip():
        p += 1
    if p >= len(lines):
        return ''
    t = int(lines[p].strip()); p += 1
    out = []
    for _ in range(t):
        while p < len(lines) and not lines[p].strip():
            p += 1
        R, C = map(int, lines[p].split()); p += 1
        rows = []
        for _ in range(R):
            if p < len(lines):
                rows.append(list(map(int, lines[p].split()))); p += 1
            else:
                rows.append([])
        out.append(solve_one(rows, R, C))
    return '\n'.join(out) + ('\n' if out else '')

def main():
    data, out_path = _read_input()
    _emit(solve(data), out_path)

if __name__ == '__main__':
    main()
