# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""python tests/bench.py [number of made-up hacks]: plays real hacks that are written down here and made-up ones, no screen, no mouse"""
import os, random, statistics as st, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "solver"))
import formulas as S

KNOWN = [
    ("Real hack 1, level 4", (7, 7, 9, 7, 1), (-24, 26), lambda a, b, c, d, e: (c - b - 3 - a*d*e, 5*a*(b - c) + e - d + 1)),
    ("Real hack 2, level 3", (7, 9, 9, 3), (720, 1370), lambda a, b, c, d: (4*a*d*(b + c - 1), a*(6*d*(b + c) + 4))),
    ("Real hack 3, level 2", (6, 4, 7), (130,), lambda a, b, c: (2*b*(a + c + 1),)),
    ("Real hack 4, level 3", (4, 4, 4, 4), (68113, -42), lambda a, b, c, d: ((d*(2*a*c + 11))**2 + b - 8, 14*c*(4*b*(a + d) - 3))),
    ("Real hack 5, level 3", (8, 2, 6, 7), (-7, 1), lambda a, b, c, d: (c*(b - a*d) - 8, b*(c + d - a) + 3)),
    ("Real hack 6, level 4", (5, 1, 0, 6, 5), (151, 3), lambda a, b, c, d, e: (6*(d*(b*e + 2) - a)**2 + c, a - 9*d*(b + (c*e)**2))),
    ("Real hack 7, level 4", (9, 7, 4, 4, 3), (-8, 1395), lambda a, b, c, d, e: (d*(a*e - c) - b, 5*d*(3*b*c*e + a - 15))),
    ("Real hack 8, level 4", (8, 2, 4, 8, 0), (1773, -90), lambda a, b, c, d, e: (c*(e*(b*d + a - 4) + 8), b*(c - a*d) - e - 2)),
    ("Real hack 9, level 4", (2, 1, 5, 4, 4), (0, 34), lambda a, b, c, d, e: (a*(c + ((b*((3*(e - d) + 8)**2 + 6))**2 + 7)**2), d*(c - b + e) - a + 4)),
]


class Board:
    def __init__(self, f, x, targets, fill=None):
        self.f, self.x, self.targets, self.locked, self.fill, self.n = f, tuple(x), tuple(targets), set(), fill, 0
        self.outputs = f(*self.x)

    def click(self, i, d):
        x = list(self.x)
        if i not in self.locked:
            x[i] = (x[i] + d) % 10
        self.n += 1
        if self.fill and self.n == self.fill[0]:
            x[self.fill[1]] = self.fill[2]
            self.locked.add(self.fill[1])
        self.x = tuple(x)
        self.outputs = self.f(*self.x)


def made_up(r, n, p_sq=0.25):
    """a random chain of layers like the real ones"""
    v = list("abcde"[:n])
    r.shuffle(v)
    e, sq = v.pop(), 0
    while v:
        take = [v.pop() for _ in range(min(len(v), r.choice((1, 1, 2))))]
        if r.random() < 0.5:
            e = f"({r.choice(('', '-'))}{e}" + "".join(r.choice("+-") + t for t in take) + (f"{r.choice('+-')}{r.randint(1, 15)}" if r.random() < 0.6 else "") + ")"
        else:
            e = f"({r.choice((1, 1, 2, 3, 4, 5, 6, 9))}*{'*'.join(take)}*{e})"
            if r.random() < 0.5:
                e = f"({e}{r.choice('+-')}{r.randint(1, 15)})"
        if sq < 2 and r.random() < p_sq:
            e, sq = f"({e}**2)", sq + 1
    return e


def run(f, x, t, fill=None, say=lambda s: None):
    b = Board(f, x, t, fill)
    s = S.Solver(b, say)
    t0 = time.perf_counter()
    ok = s.play()
    return ok, s.clicks, time.perf_counter() - t0


if __name__ == "__main__":
    for name, x, t, f in KNOWN:
        print(name, "->", "solved %s, %d clicks, %.2f s thinking" % run(f, x, t, say=lambda s: print("   ", s)), flush=True)
    r, N = random.Random(1), int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for n, outs in ((3, 1), (4, 2), (5, 2)):
        res, fails = [], []
        for _ in range(N):
            es = [made_up(r, n) for _ in range(outs)]
            f = eval(f"lambda {','.join('abcde'[:n])}: ({','.join(es)},)")
            h, x = [r.randint(0, 9) for _ in range(n)], [r.randint(0, 9) for _ in range(n)]
            q = run(f, x, f(*h))
            res.append(q)
            if not q[0]:
                fails.append((es, x, h))
        ok = [q for q in res if q[0]]
        sq = sum(q[0] for q in res)
        print(f"{n} inputs, {outs} outputs: solved {sq} of {N}; clicks median {st.median(q[1] for q in ok)}, 95% {sorted(q[1] for q in ok)[int(.95 * len(ok)) - 1]}, "
              f"most {max(q[1] for q in ok)}; thinking median {st.median(q[2] for q in res):.2f} s, most {max(q[2] for q in res):.1f} s", flush=True)
        for q in fails[:4]:
            print("    failed:", q)
