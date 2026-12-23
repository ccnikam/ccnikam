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
    # straight lines: serpentine row by row, no weaving
    path = [(-2, 0)]
    for r in range(rows):
        if r % 2 == 0:
            path += [(0, r), (cols - 1, r)]
        else:
            path += [(cols - 1, r), (0, r)]
    path.append((cols + 1, rows - 1))
    d = "M " + " L ".join(f"{cx(x):.0f} {cy(y):.0f}" for x, y in path)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
             f'viewBox="0 0 {w} {h}">']
    for (x, y), level in sorted(grid.items()):
        parts.append(
            f'<rect x="{PAD + x * (CELL + GAP)}" y="{PAD + y * (CELL + GAP)}" '
            f'width="{CELL}" height="{CELL}" rx="3" fill="{COLORS[level]}"/>')
    # snake: squares of different sizes, head biggest
    sizes = [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4]
    dur = 20
    for i, s in enumerate(sizes):
        color = SNAKE[i % len(SNAKE)]
        parts.append(
            f'<rect x="{-s/2}" y="{-s/2}" width="{s}" height="{s}" rx="{s/4}" '
            f'fill="{color}" opacity="{1 - i * 0.045:.2f}">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" '
            f'begin="{-i * 0.22:.2f}s" path="{d}"/></rect>')
    # eyes on head
    for dy in (-3.5, 3.5):
        parts.append(
            f'<circle cx="3" cy="{dy}" r="1.8" fill="#0d1117">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}"/></circle>')
    parts.append("</svg>")
    with open(out, "w") as f:
        f.write("\n".join(parts))
    print(f"wrote {out}: {cols}x{rows} grid, path {len(path)} points")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/snake-dodge.svg")
