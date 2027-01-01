"""双目标集合覆盖。用法：python solve.py [工作簿] [结果目录]。"""
import csv
import json
import math
import platform
import random
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import openpyxl

N, G = 64, 80
SEEDS = range(20261101, 20261121)
CHECKS = (0, 1, 5, 10, 20, 40, 80)
FULL = (1 << 80) - 1


def read_data(path):
    with path.open('rb') as source:
        w = openpyxl.load_workbook(source, read_only=True, data_only=True)
        rows = list(w['覆盖矩阵'].values)
        ratings = list(w['成本与风险'].values)
        w.close()
    labels = [f'S{i}' for i in range(1, 41)]
    assert list(rows[0][1:81]) == [f'E{i}' for i in range(1, 81)]
    assert [r[0] for r in rows[1:41]] == [r[0] for r in ratings[1:]] == labels
    a = np.array([r[1:81] for r in rows[1:41]])
    v = np.array([r[1:3] for r in ratings[1:]])
    assert a.shape == (40, 80) and np.isin(a, [0, 1]).all() and a.any(axis=0).all()
    assert v.shape == (40, 2) and np.issubdtype(v.dtype, np.integer) and (v > 0).all()
    return a, v


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Problem:
    def __init__(self, a, v):
        self.masks = [sum(1 << j for j, x in enumerate(row) if x) for row in a]
        self.values = [tuple(map(int, row)) for row in v]
        self.scale = v.sum(axis=0)

    def cover(self, chosen):
        covered = 0
        for i in indices(chosen):
            covered |= self.masks[i]
        return covered

    def score(self, chosen):
        c = r = 0
        for i in indices(chosen):
            dc, dr = self.values[i]
            c += dc
            r += dr
        return c, r

    def repair(self, chosen, rng):
        missing = FULL ^ self.cover(chosen)
        while missing:
            # 从新增覆盖数最多的三个仓库中随机选择。
            gains = sorted(((m & missing).bit_count(), i)
                           for i, m in enumerate(self.masks) if m & missing)
            _, i = rng.choice(gains[-3:])
            chosen |= 1 << i
            missing &= ~self.masks[i]
        order = list(indices(chosen))
        rng.shuffle(order)
        for i in order:
            candidate = chosen ^ (1 << i)
            if self.cover(candidate) == FULL:
                chosen = candidate
        return chosen

    def initial(self, rng):
        return [self.repair(sum(1 << i for i in range(40) if rng.random() < .15), rng)
                for _ in range(N)]

    def offspring(self, pool, keys, rng):
        def pick():
            i, j = rng.sample(range(len(pool)), 2)
            return pool[i if keys[i] <= keys[j] else j]
        children = []
        while len(children) < N:
            x, y = pick(), pick()
            if rng.random() < .9:
                diff = (x ^ y) & rng.getrandbits(40)
                x, y = x ^ diff, y ^ diff
            for child in (x, y):
                mutation = sum(1 << i for i in range(40) if rng.random() < 1 / 40)
                children.append(self.repair(child ^ mutation, rng))
        return children


def dominates(values):
    a, b = values[:, 0], values[:, 1]
    ax, ay = a[:, None], a[None, :]
    bx, by = b[:, None], b[None, :]
    return (ax <= ay) & (bx <= by) & ((ax < ay) | (bx < by))


def nsga_keys(v):
    d = dominates(v)
    incoming = d.sum(axis=0)
    keys = [None] * len(v)
    rank = 0
    while (front := np.flatnonzero(incoming == 0)).size:
        incoming[front] = -1
        incoming -= d[front].sum(axis=0)
        dist = np.zeros(len(front))
        for obj in v[front].T:
            order = np.argsort(obj, kind='stable')
            span = obj[order[-1]] - obj[order[0]]
            if span > 0:
                dist[order[[0, -1]]] = np.inf
                dist[order[1:-1]] += (obj[order[2:]] - obj[order[:-2]]) / span
        for i, distance in zip(front, dist):
            keys[i] = rank, -distance
        rank += 1
    return keys


def spea_select(v, scale):
    d = dominates(v)
    raw = d.T @ d.sum(axis=1)
    z = v / scale
    delta = z[:, None, :] - z[None, :, :]
    dist = np.sqrt(np.sum(delta * delta, axis=2))
    np.fill_diagonal(dist, np.inf)
    k = min(math.isqrt(len(v)), len(v) - 1)
    fit = raw + 1 / (2 + np.partition(dist, k - 1, axis=1)[:, k - 1])
    keep = list(np.flatnonzero(raw == 0))
    if len(keep) <= N:
        return list(np.argsort(fit, kind='stable')[:N]), fit
    # 按升序邻距向量做字典序比较，逐次删除最拥挤者。
    while len(keep) > N:
        neighbor_rows = np.sort(dist[np.ix_(keep, keep)], axis=1)
        remove = min(range(len(keep)), key=lambda i: tuple(neighbor_rows[i]))
        keep.pop(remove)
    return keep, fit


def front(items):
    best = {}
    risk = math.inf
    for (c, r), mask in sorted(items):
        if r < risk:
            best[c, r] = mask
            risk = r
    return best


def evolve(problem, algorithm, seed):
    rng = random.Random(seed)
    start = perf_counter()
    pop = problem.initial(rng)
    values = np.array([problem.score(m) for m in pop])
    archive, av = [], np.empty((0, 2), dtype=int)
    snapshots = {}
    for gen in range(G + 1):
        if algorithm == 'SPEA2':
            pool = pop + archive
            vv = np.concatenate((values, av))
            keep, fitness = spea_select(vv, problem.scale)
            archive = [pool[i] for i in keep]
            av = vv[keep]
            survivors, sv, keys = archive, av, fitness[keep]
        else:
            survivors, sv, keys = pop, values, nsga_keys(values)
        if gen in CHECKS:
            snapshots[gen] = front(zip(map(tuple, sv.tolist()), survivors))
        if gen == G:
            break
        children = problem.offspring(survivors, keys, rng)
        offspring_values = np.array([problem.score(m) for m in children])
        if algorithm == 'SPEA2':
            pop, values = children, offspring_values
        else:
            pool = pop + children
            vv = np.concatenate((values, offspring_values))
            pool_keys = nsga_keys(vv)
            keep = sorted(range(len(pool)), key=pool_keys.__getitem__)[:N]
            pop, values = [pool[i] for i in keep], vv[keep]
    return snapshots, perf_counter() - start


def exact_front(problem, incumbent):
    """分支枚举每个未覆盖点的可选仓库，使用支配下界剪枝。"""
    covers = [sum((1 << i) for i, m in enumerate(problem.masks) if m & (1 << j))
              for j in range(80)]
    archive = dict(incumbent)
    nodes = 0

    def search(missing, allowed, mask, c, r):
        nonlocal nodes, archive
        nodes += 1
        if any(u <= c and v <= r for u, v in archive):
            return
        if not missing:
            archive = front([*archive.items(), ((c, r), mask)])
            return
        # 对每个未覆盖点求两项最小边际代价，取各维最大值作为下界。
        options = 0
        fewest, lb_c, lb_r = 41, 0, 0
        for j in indices(missing):
            choices = covers[j] & allowed
            count = choices.bit_count()
            if count == 0:
                return
            if count < fewest:
                fewest, options = count, choices
            vv = [problem.values[i] for i in indices(choices)]
            lb_c = max(lb_c, min(x[0] for x in vv))
            lb_r = max(lb_r, min(x[1] for x in vv))
        if any(u <= c + lb_c and v <= r + lb_r for u, v in archive):
            return
        order = sorted(indices(options), key=lambda i: -(problem.masks[i] & missing).bit_count())
        for i in order:
            bit = 1 << i
            allowed ^= bit
            dc, dr = problem.values[i]
            search(missing & ~problem.masks[i], allowed, mask | bit, c + dc, r + dr)

    search(FULL, (1 << 40) - 1, 0, 0, 0)
    return archive, nodes


def hypervolume(points, reference):
    xmax, previous_risk = reference
    area = 0
    for c, r in sorted(points):
        if c < xmax and r < previous_risk:
            area += (xmax - c) * (previous_risk - r)
            previous_risk = r
    return area


def write_csv(path, columns, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)


def main():
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('BiSetCover40.xlsx')
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('results')
    out.mkdir(parents=True, exist_ok=True)
    a, v = read_data(data)
    problem = Problem(a, v)
    runs = []
    for seed in SEEDS:
        for algorithm in ('NSGA-II', 'SPEA2'):
            snapshots, sec = evolve(problem, algorithm, seed)
            runs.append((algorithm, seed, snapshots, sec))
        print('Completed seed', seed, flush=True)
    pooled = front(item for _, _, hist, _ in runs for item in hist[G].items())
    start = perf_counter()
    exact, nodes = exact_front(problem, pooled)
    exact_sec = perf_counter() - start
    print('Exact:', nodes, exact_sec, sorted(exact), flush=True)
    # Use a fixed reference defined as the componentwise maxima of all observed checkpoint points plus one.
    all_points = [p for _, _, h, _ in runs for s in h.values() for p in s] + list(exact)
    reference = tuple(max(p[i] for p in all_points) + 1 for i in range(2))
    true_hv = hypervolume(exact, reference)
    summaries, traces, solutions = [], [], []
    for algo, seed, hist, sec in runs:
        for gen, points in hist.items():
            assert all(problem.cover(mask) == FULL and problem.score(mask) == p
                       for p, mask in points.items())
            hv = hypervolume(points, reference) / true_hv
            hits = len(points.keys() & exact.keys())
            assert 0 <= hv <= 1 and all(any(c <= x and r <= y for c, r in exact) for x, y in points)
            row = [algo, seed, gen, N * (gen + 1), len(points), hits, hv]
            traces.append(row)
            if gen == G:
                summaries.append([*row, min(c for c, r in points), min(r for c, r in points), sec])
                for (c, r), mask in points.items():
                    solutions.append([algo, seed, c, r, mask.bit_count(),
                                      ' '.join(f'S{i+1}' for i in indices(mask))])
    exact_rows = []
    for (c, r), mask in sorted(exact.items()):
        assert problem.cover(mask) == FULL and problem.score(mask) == (c, r)
        exact_rows.append([c, r, mask.bit_count(), ' '.join(f'S{i+1}' for i in indices(mask))])
    cols = ['algorithm', 'seed', 'generation', 'evaluations', 'size', 'exact_hits', 'relative_hv']
    write_csv(out/'runs.csv', cols + ['min_cost', 'min_risk', 'seconds'], summaries)
    write_csv(out/'convergence.csv', cols, traces)
    write_csv(out/'pareto_runs.csv', ['algorithm','seed','cost','risk','warehouse_count','warehouses'], solutions)
    write_csv(out/'pareto_exact.csv', ['cost','risk','warehouse_count','warehouses'], exact_rows)
    stats = dict(reference=reference, exact_hv=true_hv, exact_nodes=nodes, exact_seconds=exact_sec,
                 density=float(a.mean()), warehouse_cover_range=[int(a.sum(1).min()),int(a.sum(1).max())],
                 point_cover_range=[int(a.sum(0).min()),int(a.sum(0).max())],
                 cost_range=[int(v[:,0].min()),int(v[:,0].max())],
                 risk_range=[int(v[:,1].min()),int(v[:,1].max())],
                 correlation=float(np.corrcoef(v.T)[0,1]), scale=problem.scale.tolist(),
                 platform=platform.platform(), python=platform.python_version(), numpy=np.__version__,
                 openpyxl=openpyxl.__version__)
    (out/'metadata.json').write_text(json.dumps(stats, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
