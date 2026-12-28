# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""Finds the hacking puzzle in a picture (BGR) and reads its numbers.

Nothing depends on the resolution, the window size or the shape of the screen: the boxes are found by what they look like
(a dark box with a straight white or green frame, several of the same size), then the puzzle is scaled so that a box is
always UNIT pixels high, and only then it is read. Inputs have a white frame, outputs and targets a green one; of two green
boxes at the same height the left one is the output and the right one its target. Colours are only compared with each other,
so that a red screen effect does not matter."""
import os
import cv2
import numpy as np

UNIT = 104                                   # height of a box in the picture that is read (its size in the game at 2560x1440)
N = 50                                       # side of a digit shape
SMALLEST = 14                                # boxes lower than this (in pixels of the screen) cannot be read anyway
_T = None


def templates():
    global _T
    if _T is None:
        z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "digits.npz"))
        D = z["digits"].astype(np.float32) / 255
        cells = []
        k = CELL_H / 29                      # a digit is 29 of the 50 rows high, from row 12; the middle of a character is column 25
        for d in D:                          # each digit in a cell as wide as a character. A 1 is not in the middle of its cell
            m = np.float32([[k, 0, CELL_W / 2 - 25 * k], [0, k, -12 * k]])
            cells.append(cv2.warpAffine(d, m, (CELL_W, CELL_H), flags=cv2.INTER_LINEAR))
        dash = np.zeros((CELL_H, CELL_W), np.float32)
        dash[int(CELL_H * .46):int(CELL_H * .56), int(CELL_W * .13):int(CELL_W * .87)] = 1
        _T = {"digits": D, "glyphs": z["glyphs"].astype(np.float32) / 255, "aspect": z["aspect"], "names": [str(s) for s in z["names"]],
              "cells": np.array(cells + [dash])}
    return _T


CELL_H, CELL_W = 40, 32                      # a character of the print is 0.8 times as wide as a digit is high


# ---------------------------------------------------------------- finding the boxes
def text_mask(c):
    """the light green of the numbers (not the dark green fill of a solved box, not white, not red)"""
    b, g, r = (c[..., i].astype(np.int16) for i in range(3))
    return (g > 135) & (g - b > 95) & (g - r > 25)


def white_mask(c):
    """wire and cursor"""
    return c.min(2) > 135


def frame(im, box):
    """'white', 'green' or None: the colour just outside a box. All four sides must be straight bright lines"""
    x, y, w, h = box[:4]
    H, W = im.shape[:2]
    if x < 2 or y < 2 or x + w + 2 > W or y + h + 2 > H:
        return None
    a, b = max(1, w // 10), max(1, h // 10)
    near = [im[y - 1, x + a:x + w - a], im[y + h, x + a:x + w - a], im[y + b:y + h - b, x - 1], im[y + b:y + h - b, x + w]]
    far = [im[y - 2, x + a:x + w - a], im[y + h + 1, x + a:x + w - a], im[y + b:y + h - b, x - 2], im[y + b:y + h - b, x + w + 1]]
    side = [np.maximum(p, q) for p, q in zip(near, far)]     # a thin line is blurred over two pixels
    if any((s.max(1) > 120).mean() < 0.85 for s in side):
        return None
    blue, green, red = np.median(np.concatenate(side[1:]), axis=0)      # the top may be crossed by a wire
    if blue > 125 and green > 125 and red > 125:
        return "white"
    return "green" if green > 125 and green - blue > 65 else None


def _squares(im):
    dark = (im.max(2) < 165).astype(np.uint8)
    n, _, st, _ = cv2.connectedComponentsWithStats(dark, connectivity=4)
    H, W = im.shape[:2]
    out = []
    for x, y, w, h, a in st[1:n]:
        if h < SMALLEST or w < 0.4 * h or w > 2.5 * h or h > 0.3 * H or a < 0.45 * w * h:
            continue
        kind = frame(im, (x, y, w, h))
        if kind:
            out.append((int(x), int(y), int(w), int(h), kind))
    return out


def _arrange(boxes):
    """names and pairs, or None when these boxes are not a complete puzzle. Names: the inputs left of the middle box from
    top to bottom, then the bottom row from left to right"""
    white, green = [b for b in boxes if b[4] == "white"], sorted(b for b in boxes if b[4] == "green")
    if not white or len(green) < 2:
        return None
    pairs, used = [], set()
    for i, b in enumerate(green):
        if i in used:
            continue
        for j, c in enumerate(green):
            if j > i and j not in used and abs(c[1] - b[1]) < 0.15 * b[3]:
                pairs.append((b, c))
                used |= {i, j}
                break
    if len(used) != len(green):
        return None
    pairs.sort(key=lambda p: p[0][1])
    left = min(b[0] for b in white)
    col = sorted((b for b in white if b[0] < left + 0.5 * b[2]), key=lambda b: b[1])
    row = sorted(b for b in white if b not in col)
    return {"inputs": {chr(65 + i): b for i, b in enumerate(col + row)}, "pairs": pairs}


def _puzzle(im):
    """the largest set of boxes of one size that is a complete puzzle"""
    boxes, best = _squares(im), None
    for b in boxes:
        t = 2 + 0.05 * b[3]
        same = [c for c in boxes if abs(c[2] - b[2]) <= t and abs(c[3] - b[3]) <= t]
        if best is None or (len(same), b[3]) > best[0]:
            p = _arrange(same)
            if p:
                best = ((len(same), b[3]), p)
    return best and best[1]


def _all(p):
    return list(p["inputs"].values()) + [b for q in p["pairs"] for b in q]


def layout(im):
    """where the puzzle is, or None. 'inputs' {'A': box, ...} and 'pairs' [(output, target), ...] are places in the scaled
    picture, 'screen' the input boxes and 'rect' the whole puzzle in pixels of im, 'k' the scale"""
    H = im.shape[0]
    f = 1440 / H if H > 1700 else 2.0 if H < 800 else 1.0    # large pictures: faster; small ones: thin frames stay closed
    small = im if f == 1 else cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    p = _puzzle(small)
    if p is None:
        return None
    b = [tuple(v / f for v in q[:4]) for q in _all(p)]
    h = float(np.median([q[3] for q in b]))
    x0, y0 = max(0, int(min(q[0] for q in b) - 0.3 * h)), max(0, int(min(q[1] for q in b) - 0.3 * h))
    x1, y1 = min(im.shape[1], int(max(q[0] + q[2] for q in b) + 0.3 * h)), min(H, int(max(q[1] + q[3] for q in b) + 0.3 * h))
    k = 1.0 if abs(UNIT / h - 1) < 0.03 else UNIT / h
    lay = {"rect": (x0, y0, x1, y1), "k": k}
    q = _puzzle(unit(im, lay))               # once more in the scaled picture: exact places
    if q is None or len(q["inputs"]) != len(p["inputs"]) or len(q["pairs"]) != len(p["pairs"]):
        return None
    lay.update(q)
    lay["screen"] = {n: (x0 + c[0] / k, y0 + c[1] / k, c[2] / k, c[3] / k) for n, c in q["inputs"].items()}
    return lay


def same(a, b):
    """the same boxes at the same places? A flashing red screen moves an edge by a pixel now and then"""
    if a is None or b is None or a["screen"].keys() != b["screen"].keys() or len(a["pairs"]) != len(b["pairs"]):
        return False
    return all(abs(p - q) <= 2 + 0.03 * a["screen"][n][3] for n in a["screen"] for p, q in zip(a["screen"][n], b["screen"][n]))


def unit(im, lay, cut=False):
    """the puzzle with boxes of UNIT pixels. cut: im is already only the part lay['rect'] of the screen"""
    x0, y0, x1, y1 = lay["rect"]
    c = im if cut else im[y0:y1, x0:x1]
    k = lay["k"]
    return c if k == 1 else cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def still_there(u, lay):
    """are all boxes of a known layout still there? u: from unit()"""
    return all(frame(u, b) == b[4] for b in _all(lay))


# ---------------------------------------------------------------- reading the numbers
def _norm(u, box, whole=False):
    """a digit is as high as its box allows, also in a box that is not square: a square part around the middle.
    whole: the box as it is, for a picture in which everything is stretched"""
    x, y, w, h = box[:4]
    c = u[y:y + h, x:x + w]
    if whole:
        pass
    elif w > h:
        c = c[:, (w - h) // 2:(w - h) // 2 + h]
    elif w < h - 2:
        c = cv2.copyMakeBorder(c, 0, 0, (h - w) // 2, h - w - (h - w) // 2, cv2.BORDER_CONSTANT)
    t = cv2.resize(text_mask(c).astype(np.float32), (N, N), interpolation=cv2.INTER_AREA)
    white = cv2.dilate(white_mask(c).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)
    return t, cv2.resize(white, (N, N), interpolation=cv2.INTER_AREA) > 0.05


def read_digit(u, box):
    """(digit or None, sureness 0 to 1) of an input box; covered pixels (wire, cursor) do not count"""
    a = _match(*_norm(u, box))
    if abs(box[2] / box[3] - 1) > 0.06:
        b = _match(*_norm(u, box, True))
        a = a if a[2] <= b[2] else b
    return a[:2]


def _match(t, cov):
    if t.sum() < 25:
        return None, 0.0, 9.0
    D, free = templates()["digits"], ~cov
    best = np.full(10, 9.0)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            q = np.roll(D, (dy, dx), (1, 2))
            e = (np.abs(q - t) * free).sum((1, 2)) / np.maximum((np.maximum(q, t) * free).sum((1, 2)), 1)
            best = np.minimum(best, e)
    o = np.argsort(best)
    return int(o[0]), float(max(0.0, 1 - best[o[0]] / max(best[o[1]], 1e-6))), float(best[o[0]])


def _inside(u, box, edge):
    """a box without its outermost pixels: in a picture that was enlarged the frame is blurred into the box"""
    x, y, w, h = box[:4]
    c = u[y + 2:y + h - 2, x:x + w]
    if edge:
        c = c.copy()
        c[:edge] = c[-edge:] = c[:, :edge] = c[:, -edge:] = 0
    return c


def _green(c):
    """how green: grey values instead of yes or no, for thin print"""
    c = c.astype(np.float32)
    return np.maximum(0, c[:, :, 1] - c[:, :, 0])


def _by_shape(u, box, edge=0):
    """reads separate characters. (number or None, sureness)"""
    h, c = box[3], _inside(u, box, edge)
    m = text_mask(c).astype(np.uint8)
    rows = np.flatnonzero(m[:, 2:-2].any(1))
    if len(rows) and rows[-1] - rows[0] < 0.27 * h:
        # thin strokes are only half as bright: half of the brightest green counts, not a fixed value
        v = cv2.resize(c[:, :, 1].astype(np.float32) - c[:, :, 0], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        m = (v > 0.42 * np.percentile(v, 99)).astype(np.uint8)
    H, W = m.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    # a strip as high as the box is its frame (box found one pixel off), not a 1
    parts = [i for i in range(1, n) if st[i][3] < 0.8 * H and st[i][4] >= 6]
    if not parts:
        return None, 0.0
    high = max(st[i][3] for i in parts)
    dash = {i for i in parts if st[i][2] > 1.3 * st[i][3] and st[i][2] > 0.2 * high and st[i][3] < 0.35 * high}
    parts = sorted((i for i in parts if i in dash or st[i][3] > 0.7 * high), key=lambda i: st[i][0])
    if not parts:
        return None, 0.0
    T, s, sure = templates(), "", 1.0
    for i in parts:
        gx, gy, gw, gh, _ = st[i]
        if i in dash:
            s += "-"
            continue
        g = cv2.resize((lab[gy:gy + gh, gx:gx + gw] == i).astype(np.float32), (12, 20), interpolation=cv2.INTER_AREA)
        e = np.abs(T["glyphs"] - g).mean((1, 2)) + 0.25 * np.abs(np.log(T["aspect"] / (gw / gh)))
        k = int(e.argmin())
        other = min(e[j] for j in range(len(e)) if T["names"][j] != T["names"][k])
        sure = min(sure, 1 - e[k] / max(other, 1e-6))
        s += T["names"][k]
    mid = [st[i][0] + st[i][2] / 2 for i in parts]
    step = 0.8 * high                        # a hole in the row or a number beside the middle: a character was missed
    if any(b - a > 1.5 * step for a, b in zip(mid, mid[1:])) or abs(mid[0] + mid[-1] - W) > 0.5 * step:
        return None, 0.0
    if any(st[i][2] > 1.1 * step for i in parts):
        return None, 0.0                     # two characters that touch each other
    try:
        return int(s), float(sure)
    except ValueError:
        return None, 0.0


def _by_grid(u, box, edge=0, soft=1.0):
    """reads print that is too small to separate its characters: all of them are equally wide and the number stands in the
    middle, so for every possible count it is known where each character is. (number or None, sureness)"""
    v = _green(_inside(u, box, max(2, edge)))
    top = np.percentile(v, 99.5)
    if top < 40:
        return None, 0.0
    v = np.minimum(v / top, 1)
    H, W = v.shape
    rows = np.flatnonzero((v > 0.4).any(1))
    if not len(rows):
        return None, 0.0
    high, my, best = rows[-1] + 1 - rows[0], (rows[0] + rows[-1] + 1) / 2, None
    for n in range(1, 15):
        step = min(0.46 * box[3], 0.99 * W / n)              # the print is as large as the box allows
        if not 0.75 < high * 0.8 / step < 1.35 and not (high < 0.3 * step and n < 4):
            continue
        for f in (0.97, 1.0, 1.03):
            for dx in (-0.08, 0, 0.08):
                for dy in (-0.05, 0.02):
                    w = step * f
                    hh, x0 = w / 0.8, W / 2 - n * w / 2 + dx * w
                    m = np.float32([[CELL_H / hh, 0, -x0 * CELL_H / hh], [0, CELL_H / hh, -(my + dy * hh - hh / 2) * CELL_H / hh]])
                    q = cv2.warpAffine(v, m, (CELL_W * n, CELL_H), flags=cv2.INTER_LINEAR).reshape(CELL_H, n, CELL_W).transpose(1, 0, 2)
                    a = q.reshape(n, -1) - q.reshape(n, -1).mean(1, keepdims=True)
                    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-6
                    s = a @ _blurred(round(max(0.6, 0.25 * CELL_H / hh * soft), 1))      # likeness of every character with every shape
                    s[1:, 10] = -1           # a minus only in front of a number
                    if n == 1:
                        s[0, 10] = -1
                    out = v[:, :max(0, int(x0 - 0.1 * w))].sum() + v[:, min(W, int(np.ceil(x0 + (n + 0.1) * w))):].sum()
                    score = s.max(1).mean() - 3 * out / v.sum()                          # nothing may be left over beside the number
                    if best is None or score > best[0]:
                        o = np.sort(s, axis=1)
                        best = (score, s.argmax(1), (o[:, -1] - o[:, -2]).min(), o[:, -1].min())
    if best is None or best[3] < 0.5:
        return None, 0.0
    t = "".join("0123456789-"[i] for i in best[1])
    return (int(t), float(min(1, 4 * best[2]))) if len(t) == 1 or t.lstrip("-")[:1] != "0" else (None, 0.0)


_blur = {}


def _blurred(s):
    """the shapes as blurred as small print is, ready to be compared"""
    if s not in _blur:
        C = templates()["cells"]
        b = np.array([cv2.GaussianBlur(c, (0, 0), s) for c in C]).reshape(len(C), -1)
        b = b - b.mean(1, keepdims=True)
        _blur[s] = (b / np.linalg.norm(b, axis=1, keepdims=True)).T
    return _blur[s]


def read_number(u, box, edge=0):
    """(number or None, sureness) of an output or target box. Two ways of reading: when they disagree the answer is None,
    never a guess. The game prints long numbers very small (10 digits: an eighth of the box)"""
    a, sa = _by_shape(u, box, edge)
    if a is not None and sa > 0.45 or a is not None and abs(a) < 1000 and sa > 0.3:
        return a, sa                         # clear print
    b, sb = _by_grid(u, box, edge)
    if a is None or b is None:
        c, sure = (a, sa) if b is None else (b, sb)
        return (c, sure * 0.5) if sure > 0.25 else (None, 0.0)
    if a == b:
        return a, max(sa, sb)
    return (a, sa * 0.5) if sa > 0.25 and sb < 0.1 else (None, 0.0)


def locked(u, box):
    """solved by the game: dark green fill"""
    x, y, w, h = box[:4]
    b, g, r = np.median(u[y + int(.80 * h):y + int(.95 * h), x + int(.08 * w):x + int(.92 * w)].reshape(-1, 3), axis=0)
    return bool(g > 50 and g > b + 35 and g > r + 25)


def read(im, lay=None, cut=False):
    """the whole puzzle: {'inputs': {'A': 5, ...}, 'outputs': [..], 'targets': [..], 'locked': 'A', 'sure': 0..1, 'layout'},
    None when it is not there. A number that cannot be read is None"""
    lay = lay or layout(im)
    if lay is None:
        return None
    u = unit(im, lay, cut)
    if not still_there(u, lay):
        return None
    v = {k: read_digit(u, b) for k, b in lay["inputs"].items()}
    e = int(np.ceil(lay["k"])) if lay["k"] > 1 else 0
    o = [read_number(u, p[0], e) for p in lay["pairs"]]
    t = [read_number(u, p[1], e) for p in lay["pairs"]]
    return {"inputs": {k: a for k, (a, _) in v.items()}, "outputs": [a for a, _ in o], "targets": [a for a, _ in t],
            "locked": "".join(k for k, b in lay["inputs"].items() if locked(u, b)),
            "sure": min(s for _, s in list(v.values()) + o + t), "layout": lay}
