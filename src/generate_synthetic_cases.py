import json
import math
import random
from pathlib import Path


def write_case(path, name, description, die, terminal_size, spacing, positions, nets):
    payload = {
        "name": name,
        "description": description,
        "die": list(die),
        "terminal_size": list(terminal_size),
        "terminal_spacing": spacing,
        "positions": [[int(x), int(y)] for x, y in positions],
        "nets": nets,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def clustered_positions(n, die, terminal_size, spacing, clusters, jitter, seed):
    rng = random.Random(seed)
    lx, ly, hx, hy = die
    w, h = terminal_size
    centers = []
    cols = math.ceil(math.sqrt(clusters))
    rows = math.ceil(clusters / cols)
    for i in range(clusters):
        col = i % cols
        row = i // cols
        cx = lx + (col + 0.5) * (hx - lx) / cols
        cy = ly + (row + 0.5) * (hy - ly) / rows
        centers.append((cx, cy))

    positions = []
    for i in range(n):
        cx, cy = centers[i % clusters]
        x = cx + rng.randint(-jitter, jitter)
        y = cy + rng.randint(-jitter, jitter)
        x = max(lx, min(hx - w - spacing, x))
        y = max(ly, min(hy - h - spacing, y))
        positions.append((x, y))
    return positions


def diagonal_pressure_positions(n, die, terminal_size, spacing, seed):
    rng = random.Random(seed)
    lx, ly, hx, hy = die
    w, h = terminal_size
    positions = []
    usable_w = hx - lx - w - spacing
    usable_h = hy - ly - h - spacing
    for i in range(n):
        t = i / max(1, n - 1)
        x = lx + 0.12 * usable_w + t * 0.62 * usable_w
        y = ly + 0.15 * usable_h + t * 0.55 * usable_h
        x += rng.randint(-spacing, spacing)
        y += rng.randint(-spacing, spacing)
        positions.append((x, y))
    return positions


def local_nets(positions, seed, min_fanout=2, max_fanout=4):
    rng = random.Random(seed)
    order = sorted(range(len(positions)), key=lambda i: (positions[i][0] + positions[i][1], positions[i][0]))
    nets = []
    cursor = 0
    while cursor < len(order):
        fanout = rng.randint(min_fanout, max_fanout)
        net = order[cursor:cursor + fanout]
        if len(net) >= 2:
            nets.append(net)
        cursor += fanout

    stride = max(8, len(order) // 80)
    for start in range(0, len(order) - stride, stride * 3):
        net = [order[start], order[start + stride // 2], order[start + stride]]
        nets.append(net)
    return nets


# (case key, n, die, terminal size, spacing, net count, description, position builder)
CASES = [
    dict(
        key="case1", n=300, die=(0, 0, 3600, 2400), term=(24, 24), spacing=12, nets=114,
        desc="case1: 300 terminals, 114 nets, sparse layout with mild clusters.",
        positions=lambda: clustered_positions(300, (0, 0, 3600, 2400), (24, 24), 12,
                                              clusters=120, jitter=18, seed=300),
        net_seed=1300,
    ),
    dict(
        key="case2", n=500, die=(0, 0, 4200, 3000), term=(26, 26), spacing=12, nets=190,
        desc="case2: 500 terminals, 190 nets, clustered layout with local overlaps.",
        positions=lambda: clustered_positions(500, (0, 0, 4200, 3000), (26, 26), 12,
                                              clusters=92, jitter=20, seed=500),
        net_seed=7,
    ),
    dict(
        key="case3", n=800, die=(0, 0, 5200, 3600), term=(28, 28), spacing=14, nets=288,
        desc="case3: 800 terminals, 288 nets, medium-density clustered layout.",
        positions=lambda: clustered_positions(800, (0, 0, 5200, 3600), (28, 28), 14,
                                              clusters=140, jitter=24, seed=800),
        net_seed=1800,
    ),
    dict(
        key="case4", n=1200, die=(0, 0, 6200, 4400), term=(30, 30), spacing=15, nets=427,
        desc="case4: 1200 terminals, 427 nets, medium-density layout with long-tail displacement.",
        positions=lambda: clustered_positions(1200, (0, 0, 6200, 4400), (30, 30), 15,
                                              clusters=146, jitter=39, seed=1200),
        net_seed=2,
    ),
    dict(
        key="case5", n=1500, die=(0, 0, 7200, 5200), term=(30, 30), spacing=15, nets=534,
        desc="case5: 1500 terminals, 534 nets, dense diagonal-pressure layout with high connection complexity.",
        positions=lambda: diagonal_pressure_positions(1500, (0, 0, 7200, 5200), (30, 30), 15,
                                                      seed=1500),
        net_seed=2500,
    ),
]


def main():
    out_dir = Path(__file__).resolve().parents[1] / "benchmark" / "synthetic"
    out_dir.mkdir(parents=True, exist_ok=True)

    for spec in CASES:
        positions = spec["positions"]()
        nets = local_nets(positions, seed=spec["net_seed"])
        assert len(positions) == spec["n"], (spec["key"], len(positions))
        assert len(nets) == spec["nets"], (spec["key"], len(nets), spec["nets"])
        write_case(
            out_dir / f"{spec['key']}.json",
            spec["key"],
            spec["desc"],
            die=spec["die"],
            terminal_size=spec["term"],
            spacing=spec["spacing"],
            positions=positions,
            nets=nets,
        )
        print(f"{spec['key']}: n={len(positions)} nets={len(nets)} die={spec['die']} "
              f"term={spec['term']} spacing={spec['spacing']}")


if __name__ == "__main__":
    main()


