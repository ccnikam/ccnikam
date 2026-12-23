#!/usr/bin/env python3
"""Contribution snake that dodges green squares instead of eating them.
Snake body is made of squares of different sizes."""
import heapq, re, sys, urllib.request

USER = "ccnikam"
CELL, GAP, PAD = 15, 4, 12
COLORS = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
SNAKE = ["#a371f7", "#8957e5", "#79c0ff", "#56d364", "#3fb950", "#2ea043"]

def fetch_levels():
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    cells = re.findall(
        r'id="contribution-day-component-(\d+)-(\d+)" data-level="(\d+)"', html)
    grid = {}
    for row, col, level in cells:
        grid[(int(col), int(row))] = int(level)
    cols = max(c for c, r in grid) + 1
    return grid, cols

def find_path(grid, cols):
    """Weaving route left->right that dodges contribution squares."""
    rows = 7
    def cost(x, y):
        c = 1.0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if grid.get((x + dx, y + dy), 0) > 0:
                    c += 60 if (dx, dy) == (0, 0) else 8
        return c
    # waypoints alternating top/bottom so the snake weaves
    targets = []
    step = max(6, cols // 7)
    for i, x in enumerate(range(step, cols, step)):
        targets.append((x, 0 if i % 2 == 0 else rows - 1))
    targets.append((cols - 1, 3))
    path = [(-2, 3)]
    cur = (0, 3)
    for goal in targets:
        # A*
        open_h = [(0, cur)]
        came, g = {cur: None}, {cur: 0}
        while open_h:
            _, node = heapq.heappop(open_h)
            if node == goal:
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1)):
                nxt = (node[0] + dx, node[1] + dy)
                if not (0 <= nxt[0] < cols and 0 <= nxt[1] < rows):
                    continue
                ng = g[node] + cost(*nxt) * (1.4 if dx and dy else 1)
                if nxt not in g or ng < g[nxt]:
                    g[nxt] = ng
                    came[nxt] = node
                    h = abs(goal[0] - nxt[0]) + abs(goal[1] - nxt[1])
                    heapq.heappush(open_h, (ng + h, nxt))
        seg, node = [], goal
        while node is not None and node != cur:
            seg.append(node)
            node = came.get(node)
        path.extend(reversed(seg))
        cur = goal
    path.append((cols + 1, 3))
    return path

def main(out="assets/snake-dodge.svg"):
    grid, cols = fetch_levels()
    rows = 7
    w = PAD * 2 + cols * (CELL + GAP) - GAP
    h = PAD * 2 + rows * (CELL + GAP) - GAP
    def cx(x): return PAD + x * (CELL + GAP) + CELL / 2
    def cy(y): return PAD + y * (CELL + GAP) + CELL / 2
    # only left/right/up/down, dodging contribution squares (never eats)
    blocked = {p for p, lv in grid.items() if lv > 0}
    def astar(start, goal):
        open_h = [(0, start)]
        came, g = {start: None}, {start: 0}
        while open_h:
            _, node = heapq.heappop(open_h)
            if node == goal:
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (node[0] + dx, node[1] + dy)
                if not (0 <= nxt[0] < cols and 0 <= nxt[1] < rows):
                    continue
                if nxt in blocked and nxt != goal:
                    continue
                ng = g[node] + 1
                if nxt not in g or ng < g[nxt]:
                    g[nxt] = ng
                    came[nxt] = node
                    h = abs(goal[0] - nxt[0]) + abs(goal[1] - nxt[1])
                    heapq.heappush(open_h, (ng + h, nxt))
        seg, node = [], goal
        while node is not None and node != start:
            seg.append(node)
            node = came.get(node)
        return list(reversed(seg))
    # random walk: only up/down/left/right, dodging contributions
    import random
    rng = random.Random(42)
    cells = [(2, 3)]
    cur, prev = (2, 3), None
    for _ in range(420):
        options = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dx, cur[1] + dy)
            if not (0 <= nxt[0] < cols and 0 <= nxt[1] < rows):
                continue
            if nxt in blocked or nxt == prev:
                continue
            weight = 3 if dx == 1 else 1  # drift rightwards overall
            if nxt in cells[-14:]:
                weight = 0.2
            options.append((nxt, weight))
        if not options:
            options = [((cur[0] - 1, cur[1]), 1)]
        nxt = rng.choices([o for o, w in options],
                          weights=[w for o, w in options])[0]
        prev, cur = cur, nxt
        cells.append(cur)
        if cur[0] >= cols - 2:
            break
    path = cells
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}">']
    for (x, y), level in sorted(grid.items()):
        parts.append(
            f'<rect x="{PAD + x * (CELL + GAP)}" y="{PAD + y * (CELL + GAP)}" '
            f'width="{CELL}" height="{CELL}" rx="3" fill="{COLORS[level]}"/>')
    # snake: squares of different sizes, head biggest
    sizes = [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4]
    step = 0.09  # seconds per cell
    dur = step * len(cells)
    def values(offset, dx=0, dy=0):
        pts = []
        for k in range(len(cells)):
            x, y = cells[(k - offset) % len(cells)]
            pts.append(f"{cx(x) + dx:.0f} {cy(y) + dy:.0f}")
        return ";".join(pts)
    for i, s in enumerate(sizes):
        color = SNAKE[i % len(SNAKE)]
        parts.append(
            f'<rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="{s/4}" '
            f'fill="{color}" opacity="{1 - i * 0.045:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite" '
            f'values="{values(i)}"/></rect>')
    # eyes on head
    for dy in (-3.5, 3.5):
        parts.append(
            f'<circle cx="3" cy="{dy}" r="1.8" fill="#0d1117">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite" '
            f'values="{values(0)}"/></circle>')
    parts.append("</svg>")
    with open(out, "w") as f:
        f.write("\n".join(parts))
    print(f"wrote {out}: {cols}x{rows} grid, path {len(path)} points")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/snake-dodge.svg")
