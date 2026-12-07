"""Christmas edition of the profile: a pixel-art Christmas market on a snowy night.

    gate      the market entrance: a marquee sign with my name and a big tree;
              the more I committed this week, the harder it snows
    stall     one market stall per project; side by side the stalls share one
              sky and one snowdrift, so a row reads as a single street
    stack     my main stack as five snowmen
    farewell  a sign stuck in the snow

Everything is drawn on a grid of 4x4 px pixels (see pixels.py) and every card
brings its own night sky, so one file works on light and dark GitHub.

    python scripts/snow.py --out dist
"""

from __future__ import annotations

import argparse
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402
from pixels import F3, F7, Canvas, measure, wave, wrap  # noqa: E402

USER, NAME = B.USER, B.NAME
PX = 4  # screen pixels per art pixel

# My main stack, in order of priority: (name, what with, scarf, hat)
STACK = [
    ("C#", "ASP.NET", "#e8203a", "top"),
    ("PYTHON", "AIOGRAM", "#ffc83d", "beanie"),
    ("RUST", "TAURI", "#ff7a2f", "santa"),
    ("POSTGRESQL", "DATABASE", "#3a8ee6", "earmuffs"),
    ("GO", "WEB TOOLS", "#22c3b5", "top"),
]

# One stall per public project: (repo, chalkboard text, goods on the counter)
STALLS = [
    ("islet", "DYNAMIC ISLAND FOR WINDOWS THAT REPLACES THE TASKBAR", "island"),
    ("gamedev-toolkit", "GAME-DEV SKILLS AND CHECKS FOR AI CODING AGENTS", "gamepad"),
    ("faceit-analyzer", "CS2 MATCH HISTORY INTO TRENDS AND WEAK SPOTS", "crosshair"),
    ("parcel-tracker-bot", "TELEGRAM BOT THAT TRACKS YOUR ALIEXPRESS PARCELS", "parcel"),
    ("flansee", "MY PORTFOLIO AS A LIVING ASCII HABITAT", "sprout"),
]
# GitHub picks the language with the most bytes; for these the real one is different
LANG = {"faceit-analyzer": "Go"}

# palette
SKY = ["#0b0f2e", "#10163d", "#161d4d", "#1d235d", "#26296b", "#322e78", "#3f3484"]
SNOW = ["#ffffff", "#eef4ff", "#dfe9fb", "#cddcf6"]
SNOW_BACK = ["#d6e2f8", "#bccdee", "#a9bde5", "#98afdc"]
SPECK = "#bfd0f0"
WOOD, WOOD_D, WOOD_DD, WOOD_L = "#8a5a2b", "#6b3f1f", "#4a2a14", "#b07a42"
RED, RED_D, RED_L = "#e8203a", "#a3132b", "#ff5a6e"
GREEN, GREEN_D, GREEN_L = "#22a35a", "#127040", "#43c97a"
GOLD, GOLD_D = "#ffd23f", "#c9900a"
CREAM, INK, CHALK, BOARD = "#fff4dc", "#2b2233", "#f1efe6", "#1f2d26"
BULBS = ["#ff3b5c", "#ffd23f", "#3ddc84", "#4cb3ff", "#ff8fd1"]
AWNINGS = [(RED, "#fff6e9"), (GREEN, "#fff6e9"), ("#3a6fd8", "#fff6e9"), (RED, GOLD), (GREEN, GOLD), ("#7a4fd0", "#fff6e9")]
TOY = {"peach": "#ff9a76", "text": "#2b2233", "rose": "#ff3b5c", "butter": "#ffd23f", "muted": "#8a7f99",
       "sky": "#4cb3ff", "card": "#fff6e9", "mint": "#3ddc84", "lav": "#a78bfa", "border": "#d9cdbb"}


# ── scenery ─────────────────────────────────────────────────────────────────

def sky(cv: Canvas) -> None:
    """Banded night sky; neighbouring bands interleave for a couple of rows."""
    n = len(SKY)
    for y in range(cv.h):
        f = y * n / cv.h
        i = int(f)
        c = SKY[i]
        if i and f - i < .3 and y % 2 == 0:
            c = SKY[i - 1]
        cv.rect(0, y, cv.w, 1, c)


def stars(cv: Canvas, rnd: random.Random, n: int, fx: list) -> None:
    for k in range(n):
        x, y = rnd.randrange(cv.w), rnd.randrange(int(cv.h * .55))
        if k % 4 == 0:
            fx.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#fff" class="blink" style="animation-delay:{rnd.uniform(0, 3):.1f}s"/>')
        else:
            cv.px(x, y, "#c9d1ff" if k % 3 else "#ffffff")


def drift(cv: Canvas, base: float, amp: float, seed: float, x_off: int = 0, back: bool = False,
          fx: list | None = None, rnd: random.Random | None = None) -> list[int]:
    """A snowdrift; its profile comes from world x, so cards laid side by side join up. Returns the top per column."""
    cols = SNOW_BACK if back else SNOW
    tops = []
    for x in range(cv.w):
        top = round(base + amp * wave(x + x_off, seed))
        tops.append(top)
        for y in range(top, cv.h):
            d = y - top
            c = cols[0] if d == 0 else cols[1] if d < 5 else cols[2] if d < 11 else cols[3]
            if not back and d > 2 and (x * 7 + y * 13 + int(seed * 10)) % 29 == 0:
                c = SPECK
            cv.px(x, y, c)
    if fx is not None and rnd and not back:
        for _ in range(cv.w // 18):
            x = rnd.randrange(cv.w)
            fx.append(f'<rect x="{x}" y="{tops[x] + rnd.randint(2, 8)}" width="1" height="1" fill="#8fd0ff" class="blink" '
                      f'style="animation-duration:{rnd.uniform(1.5, 3):.1f}s;animation-delay:{rnd.uniform(0, 3):.1f}s"/>')
    return tops


def snowfall(w: int, h: int, rnd: random.Random, amount: float = 1.0) -> str:
    """Pixel snowflakes falling one pixel at a time, in three layers."""
    out = []
    for layer, n, size, (s0, s1), op in (("far", 60, 1, (14, 22), .55), ("mid", 40, 1, (8, 13), .95), ("near", 18, 2, (5, 8), 1)):
        for _ in range(round(n * amount * w / 250)):
            d = rnd.uniform(s0, s1)
            out.append(f'<rect x="{rnd.randrange(-2, w + 2)}" y="-3" width="{size}" height="{size}" fill="#fff" opacity="{op}" '
                       f'style="animation:{layer} {d:.1f}s {-rnd.uniform(0, d):.1f}s steps({(h + 4) // 4}) infinite"/>')
    return "".join(out)


def lights(rnd: random.Random, x0: int, x1: int, y: int, step: int, fx: list, cv: Canvas, wire: str = "#1b2333", lit: bool = True) -> None:
    for x in range(x0, x1 + 1):
        cv.px(x, y + (1 if (x - x0) % step in (step // 2 - 1, step // 2) else 0), wire)
    for k, x in enumerate(range(x0 + step // 2, x1, step)):
        c = BULBS[k % len(BULBS)] if lit else "#5a5f70"
        cv.px(x, y + 2, "#3d4456")
        if lit:
            fx.append(f'<rect x="{x}" y="{y + 3}" width="1" height="2" fill="{c}" class="blink" '
                      f'style="animation-duration:{rnd.uniform(.8, 1.8):.1f}s;animation-delay:{rnd.uniform(0, 2):.1f}s"/>')
        else:
            cv.rect(x, y + 3, 1, 2, c)


def snow_cap(cv: Canvas, x0: int, x1: int, y: int, rnd: random.Random, drips: bool = True) -> None:
    """A pile of snow sitting on top of something that ends at row y."""
    for x in range(x0 - 1, x1 + 2):
        h = 2 + (1 if rnd.random() < .45 else 0) + (1 if x0 + 3 < x < x1 - 3 and rnd.random() < .3 else 0)
        for k in range(h):
            cv.px(x, y - k, SNOW[0] if k else SNOW[1])
        if drips and rnd.random() < .18:
            for k in range(rnd.randint(1, 3)):
                cv.px(x, y + 1 + k, "#cfe6ff")


def css(h: int, extra: str = "") -> str:
    falls = []
    for name, sway in (("far", 1), ("mid", 1), ("near", 2)):
        n = h + 4
        falls.append(f"@keyframes {name}{{0%{{transform:translate(0,0)}}25%{{transform:translate({sway}px,{n // 4}px)}}"
                     f"50%{{transform:translate(0,{n // 2}px)}}75%{{transform:translate({-sway}px,{3 * n // 4}px)}}"
                     f"100%{{transform:translate(0,{n}px)}}}}")
    return ("<style>"
            "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:.2}}.blink{animation:blink 2s steps(1) infinite}"
            + "".join(falls) + extra
            + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def card(w: int, h: int, cv: Canvas, fx: str, snow: str, extra_css: str, label: str, rounded: bool = True) -> str:
    clip = f'<clipPath id="f"><rect width="{w}" height="{h}" rx="{3 if rounded else 0}"/></clipPath>'
    body = (f'{css(h, extra_css)}<defs>{clip}</defs>'
            f'<g transform="scale({PX})" shape-rendering="crispEdges" clip-path="url(#f)">{cv.svg()}{fx}{snow}</g>')
    return B.svg(w * PX, h * PX, body, label)


def gift(cv: Canvas, x: int, y: int, w: int, h: int, box: str, ribbon: str) -> None:
    cv.rect(x, y, w, h, box)
    cv.rect(x + w // 2 - 1, y, 2, h, ribbon)
    cv.rect(x, y + 2, w, 1, ribbon)
    cv.sprite(["#..#", ".##."], x + w // 2 - 2, y - 2, {"#": ribbon})
    cv.rect(x, y, w, 1, SNOW[0])


def season(now: datetime) -> str:
    today = now.date()
    xmas = date(today.year, 12, 25)
    if today == xmas:
        return "MERRY CHRISTMAS!"
    if now.month == 1:
        return f"HAPPY {today.year}!"
    if today > xmas:
        n = (date(today.year + 1, 1, 1) - today).days
        return f"{n} DAY{'S' if n != 1 else ''} TO {today.year + 1}"
    n = (xmas - today).days
    return f"{n} DAY{'S' if n != 1 else ''} TO CHRISTMAS"


# ── the gate (hero) ─────────────────────────────────────────────────────────

STAR = ["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", "#.....#"]


def tree(cv: Canvas, cx: int, top: int, base: int, half: int, rnd: random.Random, fx: list) -> None:
    span = base - top
    for a, b, wf in ((0, .32, .36), (.2, .56, .6), (.4, .8, .84), (.6, 1.0, 1.0)):
        ya, yb = top + a * span, top + b * span
        for y in range(int(ya), int(yb) + 1):
            hw = half * wf * (y - ya) / (yb - ya) + (1 if y % 2 else 0)
            for x in range(int(cx - hw), int(cx + hw) + 1):
                c = GREEN_L if x < cx - hw * .45 else GREEN if x < cx + hw * .4 else GREEN_D
                cv.px(x, y, c)
        yb, hw = int(yb), half * wf
        for x in range(int(cx - hw), int(cx + hw) + 1):
            if (x + yb) % 3:
                cv.px(x, yb, SNOW[0])
            if x % 4 == 0:
                cv.px(x, yb + 1, SNOW[0])
    cv.rect(cx - 3, base + 1, 6, 6, WOOD_D)
    for _ in range(26):  # baubles
        x, y = rnd.randint(cx - half, cx + half), rnd.randint(top + 8, base - 2)
        if cv.get(x, y) in (GREEN, GREEN_D, GREEN_L) and cv.get(x + 1, y + 1) in (GREEN, GREEN_D, GREEN_L):
            c = rnd.choice((RED, GOLD, "#ff8fd1", "#4cb3ff"))
            cv.rect(x, y, 2, 2, c)
            cv.px(x, y, "#ffffff")
    for _ in range(46):  # lights
        x, y = rnd.randint(cx - half, cx + half), rnd.randint(top + 6, base - 1)
        if cv.get(x, y) in (GREEN, GREEN_D, GREEN_L):
            fx.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{rnd.choice(BULBS)}" class="blink" '
                      f'style="animation-duration:{rnd.uniform(.7, 1.8):.1f}s;animation-delay:{rnd.uniform(0, 2):.1f}s"/>')
    cv.sprite(STAR, cx - 3, top - 7, {"#": GOLD})
    cv.px(cx, top - 4, "#fff6c4")


def gate(data: dict, now: datetime) -> str:
    w, h = 250, 115
    rnd = random.Random(now.strftime("%Y%m%d"))
    cv, fx = Canvas(w, h), []
    week = sum(data["calendar"].get(now.date() - timedelta(days=i), 0) for i in range(7))
    amount = .6 + min(week, 160) / 160 * 1.4  # the more I commit, the harder it snows

    sky(cv)
    stars(cv, rnd, 70, fx)
    cv.disc(234, 15, 7, "#fff4d6")
    cv.disc(238, 12, 6, SKY[0])
    drift(cv, 86, 4, 1.3, back=True)
    tree(cv, 190, 14, 90, 46, rnd, fx)
    gift(cv, 162, 90, 10, 7, RED, GOLD)
    gift(cv, 205, 91, 9, 6, "#3a8ee6", "#ffffff")
    gift(cv, 215, 88, 8, 9, GREEN, RED)

    # the marquee sign on two posts
    x0, y0, x1, y1 = 6, 10, 128, 66
    cv.rect(24, y1, 4, 34, WOOD_D)
    cv.rect(106, y1, 4, 34, WOOD_D)
    cv.rect(x0, y0, x1 - x0, y1 - y0, WOOD_DD)
    cv.rect(x0 + 3, y0 + 3, x1 - x0 - 6, y1 - y0 - 6, RED)
    cv.rect(x0 + 3, y0 + 3, x1 - x0 - 6, 2, RED_L)
    cv.rect(x0 + 3, y1 - 5, x1 - x0 - 6, 2, RED_D)
    bulbs = ([(x, y0 + 1) for x in range(x0 + 2, x1 - 1, 4)] + [(x1 - 2, y) for y in range(y0 + 5, y1 - 1, 4)]
             + [(x, y1 - 2) for x in range(x1 - 5, x0, -4)] + [(x0 + 1, y) for y in range(y1 - 5, y0 + 1, -4)])
    for k, (bx, by) in enumerate(bulbs):
        fx.append(f'<rect x="{bx}" y="{by}" width="1" height="1" class="chase c{k % 3}"/>')
    first, last = NAME.upper().split()[0], NAME.upper().split()[-1]
    cx = (x0 + x1) / 2
    cv.text_c(first, cx, 17, F7, "#fff8e1", 2, shadow=RED_D)
    cv.text_c(last, cx, 34, F7, "#fff8e1", 2, shadow=RED_D)
    cv.text_c("BACKEND DEVELOPER · KYIV", cx, 53, F3, GOLD)
    snow_cap(cv, x0, x1 - 1, y0 - 1, rnd)

    # countdown board hanging under the sign
    msg = season(now)
    bw = measure(msg, F3) + 10
    bx = int(cx - bw / 2)
    cv.rect(bx + 6, y1, 1, 5, "#c9b48a")
    cv.rect(bx + bw - 7, y1, 1, 5, "#c9b48a")
    cv.rect(bx, y1 + 5, bw, 11, GOLD_D)
    cv.rect(bx + 1, y1 + 6, bw - 2, 9, CREAM)
    cv.text_c(msg, cx, y1 + 8, F3, RED_D)

    drift(cv, 99, 4, 4.1, fx=fx, rnd=rnd)
    cv.text(f"SNOWFALL: {week} COMMITS THIS WEEK", 6, 107, F3, "#7f93c4")
    extra = ("@keyframes chase{0%{fill:#ffe28a}33%{fill:#ff7a4a}66%{fill:#7a2a20}}"
             ".chase{fill:#ffe28a;animation:chase 1.2s steps(1) infinite}.c1{animation-delay:-.4s}.c2{animation-delay:-.8s}")
    return card(w, h, cv, "".join(fx), snowfall(w, h, rnd, amount), extra,
                f"{NAME}, backend developer from Kyiv, on a pixel-art market sign beside a Christmas tree, "
                f"with snow falling and snowdrifts. {msg.capitalize().rstrip('!')}. {week} commits this week.")


# ── stalls: one per project ─────────────────────────────────────────────────

SW, SH = 125, 120


def stall_scene(idx: int, rnd: random.Random, fx: list, sign: str, lit: bool) -> Canvas:
    cv = Canvas(SW, SH)
    sky(cv)
    stars(cv, rnd, 22, fx)
    drift(cv, 98, 3, 2.2, x_off=(idx % 2) * SW, back=True)
    # back wall
    cv.rect(16, 38, 94, 70, WOOD)
    for x in range(21, 110, 6):
        cv.rect(x, 38, 1, 70, WOOD_D)
    # gable roof with a thick layer of snow
    cv.poly([(8, 43), (63, 15), (118, 43)], WOOD_DD)
    for x in range(6, 121):
        top = 15 + abs(x - 63) * 28 / 55
        for k in range(1, 5 if 10 < x < 116 else 3):
            cv.px(x, int(top) - k + 1, SNOW[0] if k > 1 else SNOW[1])
    # striped awning with a scalloped edge
    a, b = AWNINGS[idx % len(AWNINGS)]
    for k, x in enumerate(range(13, 112, 6)):
        c = a if k % 2 == 0 else b
        cv.rect(x, 41, 6, 9, c)
        cv.rect(x + 1, 50, 4, 1, c)
        cv.rect(x + 2, 51, 2, 1, c)
        if rnd.random() < .5:
            cv.rect(x + 3, 52, 1, rnd.randint(1, 3), "#cfe6ff")
    lights(rnd, 13, 112, 40, 6, fx, cv, lit=lit)
    # name sign on the gable
    tw = measure(sign, F3)
    sx0, sx1 = 63 - tw // 2 - 4, 63 + (tw + 1) // 2 + 4
    cv.rect(sx0, 25, sx1 - sx0, 11, GOLD_D)
    cv.rect(sx0 + 1, 26, sx1 - sx0 - 2, 9, CREAM)
    cv.text_c(sign, 63, 28, F3, RED_D)
    snow_cap(cv, sx0, sx1 - 1, 24, rnd, drips=False)
    # counter
    cv.rect(14, 88, 98, 22, WOOD)
    for y in (94, 100, 106):
        cv.rect(14, y, 98, 1, WOOD_D)
    cv.rect(12, 86, 102, 3, WOOD_L)
    snow_cap(cv, 13, 112, 85, rnd)
    return cv


def stall(repo: dict | None, name: str, blurb: str, goods: str, idx: int, now: datetime) -> str:
    rnd = random.Random(name)
    fx: list[str] = []
    cv = stall_scene(idx, rnd, fx, name.upper(), True)
    # chalkboard with the description
    cv.rect(28, 54, 78, 31, WOOD_D)
    cv.rect(30, 56, 74, 27, BOARD)
    lines = wrap(blurb, 70, F3)[:4]
    top = 56 + (27 - (len(lines) * 6 - 1)) // 2
    for i, line in enumerate(lines):
        cv.text_c(line, 67, top + i * 6, F3, CHALK)
    # goods on the counter
    pal = dict(zip("abcd", (TOY[c] for c in B.ICON_COLORS[goods])))
    goods_cv = Canvas(SW, SH)
    goods_cv.sprite(B.ICONS[goods], 16, 77, pal)
    # stars and language painted on the counter front
    stars_n = (repo or {}).get("stargazers_count", 0)
    lang = (LANG.get(name) or (repo or {}).get("language") or "-").upper()
    cv.text_c(f"{lang} · *{stars_n}", 63, 96, F3, CREAM)
    created = (repo or {}).get("created_at")
    if created and (now - datetime.fromisoformat(created.replace("Z", "+00:00"))).days <= 45:
        cv.rect(4, 17, 17, 9, RED_D)
        cv.rect(5, 18, 15, 7, RED)
        cv.text("NEW", 6, 19, F3, "#ffffff")
    drift(cv, 109, 3, 6.7, x_off=(idx % 2) * SW, fx=fx, rnd=rnd)
    goods_svg = f'<g class="hop" style="animation-delay:{idx * .7:.1f}s">{goods_cv.svg()}</g>'
    extra = "@keyframes hop{0%,70%,100%{transform:none}80%{transform:translateY(-2px)}90%{transform:translateY(-1px)}}.hop{animation:hop 3s steps(1) infinite}"
    updated = B.ago((repo or {}).get("pushed_at"), now)
    return card(SW, SH, cv, goods_svg + "".join(fx), snowfall(SW, SH, rnd), extra,
                f"{name} stall: {blurb.capitalize()}. {lang.title()}, {stars_n} stars, updated {updated}.", rounded=False)


def closed_stall(idx: int) -> str:
    rnd = random.Random("closed")
    fx: list[str] = []
    cv = stall_scene(idx, rnd, fx, "COMING SOON", False)
    cv.rect(28, 54, 78, 31, "#7d8597")
    for y in range(56, 84, 3):
        cv.rect(29, y, 76, 1, "#a3abbd")
    cv.rect(38, 62, 58, 17, "#fff8e7")
    cv.rect(64, 60, 6, 2, GOLD)
    cv.text_c("MORE STALLS", 67, 65, F3, INK)
    cv.text_c("BEING BUILT", 67, 72, F3, "#5b4a5e")
    cv.text_c("IN PRIVATE REPOS", 63, 96, F3, CREAM)
    drift(cv, 109, 3, 6.7, x_off=(idx % 2) * SW, fx=fx, rnd=rnd)
    return card(SW, SH, cv, "".join(fx), snowfall(SW, SH, rnd), "",
                "Coming soon: more stalls are being built in private repos.", rounded=False)


# ── the stack as snowmen ────────────────────────────────────────────────────

HATS = {
    "top": (["..KKKKK..", "..KKKKK..", "..KKKKK..", "..BBBBB..", "KKKKKKKKK"], 2),
    "beanie": (["...WW...", "..CCCC..", ".CCCCCC.", "CCCCCCCC", "WWWWWWWW"], 1),
    "santa": (["......RRWW", "....RRRRWW", "..RRRRRR..", ".RRRRRRR..", "WWWWWWWWW."], 1),
    "earmuffs": (["..KKKKK..", ".K.....K.", "CC.....CC", "CC.....CC", "........."], 0),
}


def snowman(cv: Canvas, cx: int, ground: int, s: float, scarf: str, hat: str) -> None:
    r1, r2, r3 = 13 * s, 10 * s, 7 * s
    y1 = ground - r1 + 2
    y2 = y1 - r1 - r2 + 4
    y3 = y2 - r2 - r3 + 3
    body, shade, light = "#f4f8ff", "#c6d6f4", "#ffffff"
    cv.line(int(cx - r2 + 1), int(y2), int(cx - r2 - 8), int(y2 - 6), WOOD_D)
    cv.line(int(cx - r2 - 6), int(y2 - 5), int(cx - r2 - 7), int(y2 - 9), WOOD_D)
    cv.line(int(cx + r2 - 1), int(y2), int(cx + r2 + 8), int(y2 - 7), WOOD_D)
    cv.line(int(cx + r2 + 6), int(y2 - 6), int(cx + r2 + 8), int(y2 - 10), WOOD_D)
    cv.disc(cx, y1, r1, body, shade, light)
    cv.disc(cx, y2, r2, body, shade, light)
    for k in (-3, 0, 3):
        cv.rect(cx, int(y2 + k), 1, 1, INK)
    cv.disc(cx, y3, r3, body, shade)
    cv.px(cx - 2, y3 - 2, INK)
    cv.px(cx + 2, y3 - 2, INK)
    cv.rect(cx, int(y3), 4, 1, "#ff8a2a")
    cv.px(cx, y3 + 1, "#ff8a2a")
    for dx in (-2, -1, 0, 1, 2):
        cv.px(cx + dx, y3 + 3 + (0 if abs(dx) == 2 else 1), INK)
    # scarf with a hanging end
    ny = int(y3 + r3 - 1)
    cv.rect(int(cx - r3), ny, int(2 * r3) + 1, 2, scarf)
    cv.rect(cx + 2, ny + 2, 2, 5, scarf)
    cv.px(cx + 2, ny + 6, "#ffffff")
    rows, sink = HATS[hat]
    hw = len(rows[0])
    cv.sprite(rows, cx - hw // 2, int(y3 - r3 - len(rows) + 1 + sink),
              {"K": "#1d1a24", "B": scarf, "C": scarf, "W": "#fff6e9", "R": RED})


def stack_card() -> str:
    w, h = 250, 124
    rnd = random.Random("snowmen")
    cv, fx = Canvas(w, h), []
    sky(cv)
    stars(cv, rnd, 55, fx)
    cv.text("MY MAIN STACK", 8, 7, F7, "#ffffff", shadow=SKY[5])
    cv.text("IN THE ORDER I REACH FOR IT", 8, 18, F3, "#aebbe8")
    drift(cv, 88, 3, 3.3, back=True)
    men = []
    for i, (name, what, scarf, hat) in enumerate(STACK):
        m = Canvas(w, h)
        snowman(m, 25 + i * 50, 98, (1.1, 1.05, 1, .97, .94)[i], scarf, hat)
        men.append(f'<g class="hop" style="animation-delay:{i * .6:.1f}s">{m.svg()}</g>')
    signs = Canvas(w, h)
    drift(signs, 99, 3, 5.5, fx=fx, rnd=rnd)
    for i, (name, what, *_) in enumerate(STACK):
        cx = 25 + i * 50
        bw = max(measure(name, F3), measure(what, F3)) + 8
        bx = cx - bw // 2
        signs.rect(cx - 1, 114, 3, 10, WOOD_D)
        signs.rect(bx, 100, bw, 15, WOOD_D)
        signs.rect(bx + 1, 101, bw - 2, 13, WOOD_L)
        signs.text_c(name, cx, 102, F3, INK)
        signs.text_c(what, cx, 108, F3, WOOD_DD)
        snow_cap(signs, bx, bx + bw - 1, 99, rnd, drips=False)
    extra = "@keyframes hop{0%,85%,100%{transform:none}90%{transform:translateY(-1px)}}.hop{animation:hop 2.4s steps(1) infinite}"
    return card(w, h, cv, "".join(men) + signs.svg() + "".join(fx), snowfall(w, h, rnd), extra,
                "My main stack as five pixel snowmen with signs: " + ", ".join(f"{n} ({x.lower()})" for n, x, *_ in STACK) + ".")


# ── farewell (footer) ───────────────────────────────────────────────────────

SLED = [
    "..........G.Y..",
    "...GGGGG..GGGGG",
    "...GGYGG..RRYRR",
    "...GGYGG..RRYRR",
    "..WWWWWWWWWWWWW",
    "...D.......D...",
    ".DDDDDDDDDDDDDD",
    "D..............",
]


def farewell(now: datetime) -> str:
    w, h = 250, 65
    rnd = random.Random(now.strftime("%Y%m%d%H"))
    cv, fx = Canvas(w, h), []
    ny = now.year + 1 if now.month == 12 else now.year
    sky(cv)
    stars(cv, rnd, 30, fx)
    drift(cv, 42, 3, 7.7, back=True)
    cv.rect(84, 40, 3, 14, WOOD_D)
    cv.rect(163, 40, 3, 14, WOOD_D)
    cv.rect(56, 6, 138, 36, WOOD_DD)
    cv.rect(58, 8, 134, 32, CREAM)
    cv.text_c("З РІЗДВОМ!", 125, 11, F7, RED, 2, shadow="#f2c2c8")
    cv.text_c(f"MERRY CHRISTMAS & HAPPY {ny}", 125, 31, F3, GREEN_D)
    snow_cap(cv, 56, 193, 5, rnd)
    drift(cv, 53, 3, 9.1, fx=fx, rnd=rnd)
    cv.sprite(SLED, 210, 44, {"G": GREEN, "Y": GOLD, "R": RED, "W": WOOD_L, "D": RED_D})
    cv.text(f"SNOW RE-SHOVELLED HOURLY · LAST {now:%d %b %H:%M}".upper(), 6, 58, F3, "#7f93c4")
    return card(w, h, cv, "".join(fx), snowfall(w, h, rnd, 1.2), "",
                f"З Різдвом! Merry Christmas and happy {ny}: a sign in the snow and a sled with presents.")


# ── main ────────────────────────────────────────────────────────────────────

def build_all(out: Path, now: datetime, data: dict) -> int:
    out.mkdir(parents=True, exist_ok=True)
    cards = {"snow-gate": gate(data, now), "snow-stack": stack_card(), "snow-farewell": farewell(now),
             "snow-stall-soon": closed_stall(len(STALLS))}
    for i, (repo, blurb, goods) in enumerate(STALLS):
        cards[f"snow-stall-{repo}"] = stall(data["repos"].get(repo), repo, blurb, goods, i, now)
    for name, content in cards.items():
        (out / f"{name}.svg").write_text(content, encoding="utf-8")
    return len(cards)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    out = Path(ap.parse_args().out)
    now = B.kyiv_now()
    if os.environ.get("SNOW_DATE"):  # preview another day, e.g. SNOW_DATE=2026-12-25
        d = date.fromisoformat(os.environ["SNOW_DATE"])
        now = now.replace(year=d.year, month=d.month, day=d.day)
    data = B.fetch()
    if not data["user"]:
        raise SystemExit("GitHub API unavailable, not writing cards")
    for repo, _, _ in STALLS:
        if repo not in data["repos"]:
            print(f"::warning::{repo} is not a public repo of {USER}, remove it from STALLS and the README")
    print(f"wrote {build_all(out, now, data)} snow cards to {out}")


if __name__ == "__main__":
    main()
