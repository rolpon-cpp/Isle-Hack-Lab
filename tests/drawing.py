# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""Draws a puzzle like the one in the game, in any size and shape, and reacts to clicks. Has its own clock."""
import functools, os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "solver"))
import reader as R

GREEN, WHITE, DARK, SOLVED = (0, 255, 85), (255, 255, 255), (24, 24, 24), (8, 92, 0)
FORMULA = lambda *v: (v[2] - v[1] - 3 - v[0] * v[3] * v[4], 5 * v[0] * (v[1] - v[2]) + v[4] - v[3] + 1)


@functools.lru_cache(maxsize=None)
def number(text, w, h):
    """the inside of a box of w x h pixels: the print is as large as the box allows, never stretched"""
    Z = 4
    step = min(0.46 * h, 0.99 * w / len(text)) * Z
    high, im = step / 0.8, np.full((h * Z, w * Z), 0.0, np.float32)
    for i, ch in enumerate(text):
        mx, my = w * Z / 2 + (i - (len(text) - 1) / 2) * step, h * Z / 2
        if ch == "-":
            im[int(my - high * .05):int(my + high * .05) + 1, int(mx - step * .37):int(mx + step * .37)] = 1
            continue
        g = R.templates()["digits"][int(ch)]
        k = high / 29                        # a digit is 29 of 50 rows high in the file
        m = np.float32([[k, 0, mx - 25 * k], [0, k, my - 26.5 * k]])
        im = np.maximum(im, np.clip((cv2.warpAffine(g, m, (w * Z, h * Z), flags=cv2.INTER_CUBIC) - 0.25) * 2, 0, 1))
    a = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)[:, :, None]
    return (np.array(DARK) * (1 - a) + np.array(GREEN) * a).astype(np.uint8)


class Game:
    """stands in for screen.Screen. size: of the window, at: its place on the desktop"""
    def __init__(self, vals, goal=(5, 5, 4, 2, 2), size=(2560, 1440), at=(0, 0), red=0.0, formula=FORMULA, delay=0.067):
        self.v, self.f, self.size, self.at, self.red, self.delay = list(vals), formula, size, at, red, delay
        self.target, self.now, self.queue, self.lock = formula(*goal), 0.0, [], set()
        self.kx, self.ky = size[0] / 2560, size[1] / 1440
        self.boxes = [(446, 604), (446, 906), (628, 1088), (780, 1088), (930, 1088)][:len(vals)]
        self.out = [(1112, 604), (1112, 903)][:len(self.target)]
        self.pos, self.front, self.stop, self.open, self.dead, self.sent, self.fill = (5, 5), True, False, True, False, [], None

    # what the solver calls
    def clock(self): return self.now
    def in_front(self): return self.front
    def panic(self): return self.stop
    def cursor(self): return self.pos
    def window(self): return (*self.at, self.at[0] + self.size[0], self.at[1] + self.size[1])
    def move(self, x, y): self.pos = (x, y); self.sleep(0.04)

    def sleep(self, s):
        self.now += s
        while self.queue and self.queue[0][0] <= self.now:
            _, i, d = self.queue.pop(0)
            self.v[i] = (self.v[i] + d) % 10
        if self.fill and self.now >= self.fill[0]:
            self.v[self.fill[1]] = self.fill[2]; self.lock.add(self.fill[1]); self.fill = None

    def press(self, left):
        x, y = (self.pos[0] - self.at[0]) / self.kx, (self.pos[1] - self.at[1]) / self.ky
        hit = [i for i, (a, b) in enumerate(self.boxes) if a <= x <= a + 104 and b <= y <= b + 104]
        self.sent.append((left, hit))
        if hit and not self.dead:
            self.queue.append((self.now + self.delay, hit[0], 1 if left else -1))
        self.sleep(0.045)

    def grab(self, rect):
        self.now += 0.008
        x0, y0, x1, y1 = (a - b for a, b in zip(rect, self.at * 2))
        return np.ascontiguousarray(picture(self.size, tuple(self.boxes), tuple(self.v), tuple(self.lock), tuple(self.out), tuple(self.f(*self.v)), tuple(self.target), self.red, self.open)[y0:y1, x0:x1])


@functools.lru_cache(maxsize=4)
def picture(size, boxes, v, lock, out, now, target, red, shown):
    kx, ky = size[0] / 2560, size[1] / 1440
    im = np.zeros((size[1], size[0], 3), np.uint8)
    px, py = lambda a: int(round(a * kx)), lambda a: int(round(a * ky))
    t = max(1, int(round(4 * min(kx, ky))))
    w, h = px(104), py(104)

    def bar(x, y, a, b, c): im[py(y):max(py(y) + 1, py(y + b)), px(x):max(px(x) + 1, px(x + a))] = c

    def box(x, y, edge, inside):
        im[py(y) - t:py(y) + h + t, px(x) - t:px(x) + w + t] = edge
        im[py(y):py(y) + h, px(x):px(x) + w] = inside
    if shown:
        cv2.rectangle(im, (px(679), py(655)), (px(1015), py(991)), GREEN, t)
        for i, (x, y) in enumerate(boxes):
            box(x, y, WHITE, DARK)
            c = number(str(v[i]), w, h)
            im[py(y):py(y) + h, px(x):px(x) + w] = np.where((c.max(2) < 60)[:, :, None], np.uint8(SOLVED), c) if i in lock else c
        x, y = boxes[-1]
        bar(x + 59, 993, 8, y + 35 - 993, WHITE)             # the wire that runs into the last box
        for (x, y), a, b in zip(out, now, target):
            bar(x + 104, y + 47, 131, 10, (0, 255, 0) if a == b else (0, 0, 255))
            for xx, n in ((x, a), (x + 235, b)):
                box(xx, y, GREEN, number(str(n), w, h))
    return (im * (1 - red) + np.array((0, 0, 110)) * red).astype(np.uint8) if red else im
