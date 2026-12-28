# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""Finds the hidden formulas of an Isle hack from readings and says which digits solve it.

Every formula seen so far is a chain of layers around each other, each input in exactly one layer:
    value = K  +- inputs  +  g * inputs * inner      (or inner squared)
peel() takes such layers off from the outside: an input that always moves the value by 1 per digit is added or subtracted,
an input the rest is proportional to is a factor, and what is left over is the next value, for fewer inputs.
Solver.play() uses it on a board: test clicks, formula, walk to the nearest solution, compare every step with the
prediction, and think again when one is wrong. No screen and no mouse in here."""
import itertools, math, time
import numpy as np

K_MAX = 40                                   # largest constant that is tried where it cannot be calculated


class Layer:
    """K + sum(coefficient * x) + g * product(T) * inner (squared if sq); inner None = 1"""
    __slots__ = ("K", "L", "T", "g", "sq", "inner")

    def __init__(self, K, L, T, g, sq, inner):
        self.K, self.L, self.T, self.g, self.sq, self.inner = K, L, T, g, sq, inner

    def value(self, x):
        """x: one number or one array per input"""
        v = self.K
        for i, s in self.L:
            v = v + s * x[i]
        if self.g:
            q = self.g
            for t in self.T:
                q = q * x[t]
            if self.inner is not None:
                p = self.inner.value(x)
                q = q * (p * p if self.sq else p)
            v = v + q
        return v

    def tidy(self):
        """the same formula with the common factors of inner layers on the outside"""
        if self.inner is None:
            return self
        i = self.inner.tidy()
        c = math.gcd(i.K, i.g, *(s for _, s in i.L)) or 1
        i = Layer(i.K // c, tuple((j, s // c) for j, s in i.L), i.T, i.g // c, i.sq, i.inner)
        return Layer(self.K, self.L, self.T, self.g * (c * c if self.sq else c), self.sq, i)

    def cost(self):
        """how complicated: the simplest formula that fits comes first"""
        c = 1 + math.log2(1 + abs(self.K)) + (math.log2(abs(self.g)) if self.g else 0) + (1.5 if self.sq else 0)
        c += sum(math.log2(abs(s)) for _, s in self.L)
        return c + (self.inner.cost() if self.inner is not None else 0)

    def text(self, names):
        parts = []
        if self.g:
            f = [names[t] for t in self.T]
            if self.inner is not None:
                f.append(f"({self.inner.text(names)})" + ("^2" if self.sq else ""))
            if abs(self.g) != 1 or not f:
                f.insert(0, str(abs(self.g)))
            parts.append((self.g > 0, "*".join(f)))
        parts += [(s > 0, (f"{abs(s)}*" if abs(s) > 1 else "") + names[i]) for i, s in self.L]
        if self.K or not parts:
            parts.append((self.K >= 0, str(abs(self.K))))
        parts.sort(key=lambda p: not p[0])
        return "".join((" + " if i else "") + t if up else (" - " if i else "-") + t for i, (up, t) in enumerate(parts))


def _lines(D, n):
    """per input: groups of readings in which only this input differs"""
    out = []
    for j in range(n):
        g = {}
        for k in D:
            g.setdefault(k[:j] + k[j + 1:], []).append(k)
        out.append([sorted(v, key=lambda k: k[j]) for v in g.values() if len(v) > 1])
    return out


def _project(D, keep):
    """readings with only the inputs keep; None if one combination has two values"""
    out = {}
    for k, v in D.items():
        q = tuple(k[j] for j in keep)
        if out.setdefault(q, v) != v:
            return None
    return out


def _signs(R, n, deep=False):
    """R: absolute values. The signs follow from the value being linear along each input. Returns possible signed readings"""
    lines = [(j, g) for j, l in enumerate(_lines(R, n)) for g in l if len(g) > 2]
    start = next((k for k, v in R.items() if v), None)
    if start is None:
        return []
    S = {k: 0 for k, v in R.items() if v == 0}
    S[start] = R[start]
    todo, again = lines, True
    while again and todo:
        again, rest = False, []
        for j, g in todo:
            if not any(S.get(k) for k in g):
                rest.append((j, g))
                continue
            a, b = g[0], g[1]
            fits = set()
            for sa, sb in itertools.product((1, -1), repeat=2):
                va, vb, dx = sa * R[a], sb * R[b], b[j] - a[j]
                line = []
                for k in g:
                    num = va * dx + (vb - va) * (k[j] - a[j])
                    if num % dx or abs(num // dx) != R[k] or (k in S and S[k] != num // dx):
                        break
                    line.append(num // dx)
                else:
                    fits.add(tuple(line))
            if len(fits) == 1:
                for k, v in zip(g, fits.pop()):
                    again |= k not in S
                    S[k] = v
            elif fits:
                rest.append((j, g))
        todo = rest
    out = [S] if len(S) > 1 else []
    if dict(R) != S:
        out.append(dict(R))                  # never negative, for example a square with a factor
        if deep:                             # a square minus something: negative only where the value is small
            small = sorted((k for k, v in R.items() if v), key=lambda k: R[k])[:5]
            for m in range(1, len(small) + 1):
                for flip in itertools.combinations(small, m):
                    out.append({k: -v if k in flip else v for k, v in R.items()})
    return out


def _square(n):
    return n >= 0 and math.isqrt(n) ** 2 == n


def _constants(vals, loners, G):
    """constants K for a layer without factors: either all (value - K) are squares times one number, or they have a common
    factor larger than K"""
    vals = sorted(set(vals), key=abs)
    a, ks = vals[0], set()
    tries = {G * k for k in range(-K_MAX, K_MAX + 1)}
    if not loners:
        tries |= set(range(-K_MAX, K_MAX + 1))
    for K in tries:
        ref = next(v - K for v in vals if v != K)
        if all(_square(ref * (v - K)) for v in vals):
            ks.add(K)
    gd = math.gcd(*(v - a for v in vals))
    for g in range(2, min(gd, 1000) + 1):
        if gd % g == 0 and (a % g or loners):
            ks.add(a % g)
    return ks


def peel(ids, D, end, must_add=False, idle=0, memo=None):
    """peel_ with a memory: the same rest often comes up on several ways"""
    memo = {} if memo is None else memo
    key = (tuple(ids), frozenset(D.items()), must_add, idle)
    if key not in memo:
        memo[key] = _peel(ids, D, end, must_add, idle, memo)
    return memo[key]


def _peel(ids, D, end, must_add, idle, memo):
    """all layers (with everything inside them) that explain the readings D {digits of the inputs ids: value}. The values
    may be a multiple of the true ones, tidy() sorts out common factors at the end: dividing by them here went wrong when all
    tested digits happened to be even.
    idle: how many layers in a row took no input off (0 and 1 are their own squares, that would never end)"""
    out, n = [], len(ids)
    if memo.get("fixed") and n and D and len(set(D.values())) == 1 and all(len({k[j] for k in D}) > 2 for j in range(n)):
        return [Layer(next(iter(D.values())), (), (), 0, False, None)]       # a digit fixed at 0 can switch off other inputs for good
    if not D or idle > 2 or time.perf_counter() > end or (n and len(set(D.values())) == 1):
        return out                           # inputs that never changed anything here: more tests are needed
    G = math.gcd(*D.values()) or 1
    lines = _lines(D, n)
    choice = []
    for j in range(n):                       # added or subtracted: the same step everywhere, and all values are multiples of it
        steps = {(D[b] - D[a]) / (b[j] - a[j]) for g in lines[j] for a, b in zip(g, g[1:])}
        choice.append([0] + ([G] if steps == {float(G)} else [-G] if steps == {-float(G)} else []))
    for signs in itertools.product(*choice):
        L = [j for j in range(n) if signs[j]]
        R = [j for j in range(n) if not signs[j]]
        U = _project({k: v - sum(signs[j] * k[j] for j in L) for k, v in D.items()}, R)
        if U is None:
            continue
        lon = tuple((ids[j], signs[j]) for j in L)
        if not R:
            out.append(Layer(U[()], lon, (), 0, False, None))
            continue
        m = len(R)
        ul = _lines(U, m)
        for size in range(m + 1):
            for T in itertools.combinations(range(m), size):
                rest = [j for j in range(m) if j not in T]
                if T:                        # the value without the constant is proportional to a factor: two readings give K
                    ks = set()
                    for t in T:
                        for g in ul[t]:
                            for a, b in zip(g, g[1:]):
                                num, dx = U[a] * b[t] - U[b] * a[t], b[t] - a[t]
                                ks.add(num // dx if num % dx == 0 else None)
                    if len(ks) != 1 or None in ks:
                        continue
                elif len(set(U.values())) > 1:
                    ks = _constants(U.values(), bool(L), G)
                else:
                    continue
                for K in sorted(ks, key=abs):
                    if must_add and not K and not L and T:
                        continue             # factor of a factor: the same formula in another spelling
                    q, bad = {}, False
                    for k, v in U.items():
                        P = 1
                        for t in T:
                            P *= k[t]
                        if P == 0:
                            bad = v != K
                        elif (v - K) % P:
                            bad = True
                        else:
                            q[k] = (v - K) // P
                        if bad:
                            break
                    if bad or not q:
                        continue
                    q = _project(q, rest)
                    if q is None:
                        continue
                    t_ids, r_ids = tuple(ids[R[t]] for t in T), [ids[R[j]] for j in rest]
                    if not rest:
                        if T and q[()]:
                            out.append(Layer(K, lon, t_ids, q[()], False, None))
                        continue
                    g = math.gcd(*q.values())
                    if g == 0:
                        continue
                    deeper = 0 if L or T else idle + 1
                    if T or (g > 1 and 0 <= K < g and (K or L)):
                        for inner in peel(r_ids, q, end, True, deeper, memo):
                            if T or inner.L:
                                out.append(Layer(K, lon, t_ids, 1, False, inner))
                    s = 1 if min(q.values()) >= 0 else -1 if max(q.values()) <= 0 else 0
                    if s and len(q) > 2 and all(math.isqrt(s * v // g) ** 2 == s * v // g for v in q.values()):
                        r = next(c for c in range(math.isqrt(g), 0, -1) if g % (c * c) == 0) if g < 10 ** 8 else 1
                        for signed in _signs({k: math.isqrt(s * v // g) * r for k, v in q.items()}, len(rest), memo.get("deep")):
                            for inner in peel(r_ids, signed, end, False, deeper, memo):
                                out.append(Layer(K, lon, t_ids, s * g // (r * r), True, inner))
    return out


_grid = {}


def grid(n):
    if n not in _grid:
        _grid[n] = np.array(list(itertools.product(range(10), repeat=n)), dtype=np.int64)
    return _grid[n]


def formulas(readings, out, seconds=1.0, most=12, deep=False, fixed=None):
    """[(cost, Layer, its values for all digits)] that fit output number out of readings {digits: outputs}, simplest first,
    each function once. An output of None (could not be read) is left out.
    fixed {input number: digit}: these inputs count as constants, only readings with these digits are used"""
    n, fixed = len(next(iter(readings))), fixed or {}
    ids = [i for i in range(n) if i not in fixed]
    D = {x: y[out] for x, y in readings.items() if y[out] is not None and all(x[i] == d for i, d in fixed.items())}
    if not D:
        return []
    found, seen = [], set()
    got = [f.tidy() for f in peel(ids, {tuple(x[i] for i in ids): v for x, v in D.items()}, time.perf_counter() + seconds, memo={"deep": deep, "fixed": bool(fixed)}) if all(f.value(x) == v for x, v in D.items())]
    if not got and not deep:
        return formulas(readings, out, seconds / 3, most, True, fixed)
    for f in sorted(got, key=Layer.cost):
        G = np.broadcast_to(np.asarray(f.value([grid(n)[:, i] for i in range(n)]), dtype=np.int64), (10 ** n,))
        key = G.tobytes()
        if key not in seen:
            seen.add(key)
            found.append((f.cost(), f, G))
            if len(found) >= most:
                break
    return found


def way(a, b):
    """clicks from digit a to digit b, negative = right clicks"""
    d = (b - a) % 10
    return d if d <= 5 else d - 10


class Solver:
    """plays one board. The board has x (tuple of digits), outputs, targets, locked (set of input numbers) and
    click(input number, +1 or -1), which changes them. More than one input may change: the game fills in digits"""

    def __init__(self, board, say=lambda s: None, names="ABCDEFGHIJ", most_clicks=150):
        self.b, self.say, self.names, self.most = board, say, names, most_clicks
        self.seen, self.clicks, self.fits, self.fit_time, self.round = {}, 0, None, 0.0, 0
        self.learn()

    def learn(self):
        self.seen[self.b.x] = tuple(self.b.outputs)

    def done(self):
        return tuple(self.b.outputs) == tuple(self.b.targets)

    def click(self, i, d):
        self.b.click(i, d)
        self.clicks += 1
        self.learn()

    def think(self):
        """formulas for every output from all readings so far"""
        t = time.perf_counter()
        fixed = {i: self.b.x[i] for i in self.b.locked}      # filled in by the game, perhaps before this input was ever tested
        self.fits = [formulas(self.seen, k) or self.short(k) or (formulas(self.seen, k, fixed=fixed) if fixed else [])
                     for k in range(len(self.b.targets))]
        t = time.perf_counter() - t
        self.fit_time += t
        self.say(f"THINK  {len(self.seen)} different readings so far, searched {t * 1000:.0f} ms")
        for k, fits in enumerate(self.fits):
            self.say(f"       out{k + 1}: " + (f"{len(fits)}{' or more' if len(fits) >= 12 else ''} formula{'s' * (len(fits) != 1)} fit" if fits else "no formula fits yet, more tests needed"))
            for _, f, _ in fits[:3]:         # simplest first
                self.say(f"          {f.text(self.names)}")
        return all(self.fits)

    def short(self, k):
        """once more without the very long numbers: they are printed so small that one may have been misread"""
        rest = {x: y for x, y in self.seen.items() if y[k] is not None and abs(y[k]) < 10 ** 7}
        return formulas(rest, k) if len(self.b.x) < len(rest) < len(self.seen) else []

    def goal(self):
        """nearest solution under the simplest formulas that have one"""
        n = len(self.b.x)
        pairs = sorted(itertools.product(*self.fits), key=lambda c: sum(f[0] for f in c))
        now, X = np.array(self.b.x), grid(n)
        for c in pairs[:60]:
            ok = np.all([f[2] == (t + 2 ** 63) % 2 ** 64 - 2 ** 63 for f, t in zip(c, self.b.targets)], axis=0)      # as int64 wraps
            for i in self.b.locked:
                ok &= X[:, i] == self.b.x[i]
            S = X[ok]
            if len(S):
                d = np.abs(S - now)
                return tuple(int(v) for v in S[np.minimum(d, 10 - d).sum(1).argmin()]), c, len(S)
        return None

    def probe(self):
        """tests: every input two steps, away from 0 because a 0 hides what it is multiplied with. Later rounds start from
        other digits and take another order"""
        self.round += 1
        free = [i for i in range(len(self.b.x)) if i not in self.b.locked]
        if self.round > 1:
            free = free[self.round % len(free):] + free[:self.round % len(free)]
        for i in free:
            x = self.b.x[i]
            d = 1 if x <= 7 and (self.round % 2 or x < 3) else -1
            if self.round > 2:               # the first rounds only show digits close to the start: go where nothing is known
                new = {e: sum(self.b.x[:i] + ((x + e * k) % 10,) + self.b.x[i + 1:] not in self.seen for k in (1, 2, 3)) for e in (1, -1)}
                d = max(new, key=lambda e: (new[e], e == d))
            if not self.done():
                self.say(f"TEST   what does box {self.names[i]} do? (round {self.round})")
            for _ in range(2 if self.round < 3 else 3):
                if self.done() or i in self.b.locked:
                    break
                self.click(i, d)
            if self.done():
                return
            if self.round > 1 and self.think() and self.goal():
                return

    def play(self):
        while not self.done():
            if self.clicks >= self.most:
                return False
            if not (self.think() if self.clicks else False):
                self.probe()
                if self.done() or not self.think():
                    continue
            g = self.goal()
            if g is None:
                self.probe()
                continue
            goal, c, many = g
            for k, f in enumerate(c):
                self.say(f"USE    out{k + 1} = {f[1].text(self.names)} = {self.b.targets[k]}")
            self.say(f"PLAN   {many} of {10 ** len(goal)} combinations solve{'s' * (many == 1)} it. Nearest: "
                     + " ".join(f"{self.names[i]}={v}" for i, v in enumerate(goal)) + f", {sum(abs(way(a, b)) for a, b in zip(self.b.x, goal))} clicks away")
            before = self.clicks
            wrong = False
            for i in sorted(range(len(goal)), key=lambda i: abs(way(self.b.x[i], goal[i]))):
                while self.b.x[i] != goal[i] and not wrong and not self.done():
                    locked = set(self.b.locked)
                    self.click(i, 1 if way(self.b.x[i], goal[i]) > 0 else -1)
                    wrong = set(self.b.locked) != locked or any(o is not None and f[1].value(self.b.x) != o for f, o in zip(c, self.b.outputs))
                if wrong or self.done():
                    break
            if wrong:
                self.say("CHECK  a number was not as predicted (or the game filled one in), thinking again")
            elif not self.done() and self.clicks == before:
                self.probe()
        return True
