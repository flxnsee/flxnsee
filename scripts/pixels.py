"""A tiny pixel-art canvas that renders to SVG, plus two pixel fonts.

Draw into a grid of colours, then `svg_rects` turns it into as few <rect>s as it
can (horizontal runs, merged downwards while they repeat). Animated bits such as
falling snow or twinkling bulbs are separate elements placed on the same grid.
"""

from __future__ import annotations

import math


class Canvas:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.g: list[list[str | None]] = [[None] * w for _ in range(h)]

    def px(self, x: float, y: float, c: str | None) -> None:
        x, y = int(x), int(y)
        if c and 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def get(self, x: int, y: int) -> str | None:
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def rect(self, x: float, y: float, w: float, h: float, c: str) -> None:
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.px(xx, yy, c)

    def frame(self, x: int, y: int, w: int, h: int, c: str) -> None:
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def disc(self, cx: float, cy: float, r: float, c: str, shade: str | None = None, light: str | None = None) -> None:
        """Filled circle; `shade` darkens the lower right rim, `light` adds a highlight top left."""
        for yy in range(int(cy - r) - 1, int(cy + r) + 2):
            for xx in range(int(cx - r) - 1, int(cx + r) + 2):
                dx, dy = xx + .5 - cx, yy + .5 - cy
                if dx * dx + dy * dy <= r * r:
                    col = c
                    if shade and (dx + r * .3) ** 2 + (dy + r * .3) ** 2 > (r * 1.05) ** 2:
                        col = shade
                    if light and (dx + r * .4) ** 2 + (dy + r * .4) ** 2 < (r * .28) ** 2:
                        col = light
                    self.px(xx, yy, col)

    def poly(self, pts: list[tuple[float, float]], c: str) -> None:
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            yc, xs = y + .5, []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(round(a), round(b)):
                    self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: str) -> None:
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def sprite(self, rows: list[str], x: int, y: int, pal: dict, scale: int = 1) -> None:
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch in pal:
                    self.rect(x + c * scale, y + r * scale, scale, scale, pal[ch])

    def text(self, s: str, x: int, y: int, font: dict, c: str, scale: int = 1, shadow: str | None = None) -> int:
        for dx, dy, col in ([(scale, scale, shadow)] if shadow else []) + [(0, 0, c)]:
            cx = x
            for ch in s:
                g = font.get(ch, font[" "])
                self.sprite(g, cx + dx, y + dy, {"#": col}, scale)
                cx += (len(g[0]) + 1) * scale
        return measure(s, font) * scale

    def text_c(self, s: str, cx: float, y: int, font: dict, c: str, scale: int = 1, shadow: str | None = None) -> None:
        self.text(s, int(cx - measure(s, font) * scale / 2), y, font, c, scale, shadow)

    def svg(self) -> str:
        """The grid as <rect>s grouped by colour, in grid units (scale the parent)."""
        open_: dict[tuple[int, int, str], int] = {}
        done: list[tuple[str, int, int, int, int]] = []
        for y in range(self.h + 1):
            runs = set()
            if y < self.h:
                row, x = self.g[y], 0
                while x < self.w:
                    c = row[x]
                    if c is None:
                        x += 1
                        continue
                    x1 = x
                    while x1 < self.w and row[x1] == c:
                        x1 += 1
                    runs.add((x, x1, c))
                    x = x1
            for key in list(open_):
                if key not in runs:
                    x0, x1, c = key
                    done.append((c, x0, open_.pop(key), x1 - x0, y - 0))
            for key in runs:
                open_.setdefault(key, y)
        by_colour: dict[str, list[str]] = {}
        for c, x, y0, w, y1 in done:
            by_colour.setdefault(c, []).append(f'<rect x="{x}" y="{y0}" width="{w}" height="{y1 - y0}"/>')
        return "".join(f'<g fill="{c}">{"".join(rs)}</g>' for c, rs in by_colour.items())


def measure(s: str, font: dict) -> int:
    return sum(len(font.get(ch, font[" "])[0]) + 1 for ch in s) - 1 if s else 0


def wrap(text: str, width: int, font: dict) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if measure(cand, font) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    return lines + [cur]


# 5x7, for big letters (Latin capitals, digits, and the Cyrillic the footer needs)
F7 = {
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    "!": ["##", "##", "##", "##", "##", "..", "##"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "З": [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    "Д": ["..##.", ".#.#.", ".#.#.", ".#.#.", ".#.#.", "#####", "#...#"],
}
for cyr, lat in zip("АВЕКМНОРСТІ", "ABEKMHOPCTI"):
    F7[cyr] = F7[lat]

# 3x5, for everything small
F3 = {
    " ": ["..", "..", "..", "..", ".."], "·": [".", ".", "#", ".", "."], "-": ["...", "...", "###", "...", "..."],
    ":": [".", "#", ".", "#", "."], "!": ["#", "#", "#", ".", "#"], ".": [".", ".", ".", ".", "#"], ",": [".", ".", ".", "#", "#"],
    "/": ["..#", "..#", ".#.", "#..", "#.."], "#": ["#.#.", "####", "#.#.", "####", "#.#."], "'": ["#", "#", ".", ".", "."],
    "&": [".#..", "#.#.", ".#..", "#.##", ".##."], "*": [".#.", "###", ".#.", "#.#", "..."], "+": ["...", ".#.", "###", ".#.", "..."],
    "A": [".#.", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."], "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."], "E": ["###", "#..", "##.", "#..", "###"], "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".##"], "H": ["#.#", "#.#", "###", "#.#", "#.#"], "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."], "K": ["#.#", "##.", "#..", "##.", "#.#"], "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"], "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."], "P": ["##.", "#.#", "##.", "#..", "#.."], "Q": [".#.", "#.#", "#.#", "##.", ".##"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"], "S": [".##", "#..", ".#.", "..#", "##."], "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"], "V": ["#.#", "#.#", "#.#", "#.#", ".#."], "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"], "Y": ["#.#", "#.#", ".#.", ".#.", ".#."], "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"], "1": [".#.", "##.", ".#.", ".#.", "###"], "2": ["##.", "..#", ".#.", "#..", "###"],
    "3": ["##.", "..#", ".#.", "..#", "##."], "4": ["#.#", "#.#", "###", "..#", "..#"], "5": ["###", "#..", "##.", "..#", "##."],
    "6": [".##", "#..", "###", "#.#", "###"], "7": ["###", "..#", ".#.", ".#.", ".#."], "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "##."],
}


def wave(x: float, seed: float) -> float:
    """A smooth, repeatable bumpy profile; feed it world x so neighbouring cards line up."""
    return math.sin(x / 9 + seed) * .55 + math.sin(x / 23 + seed * 2.3) * .35 + math.sin(x / 4.7 + seed * .7) * .1
