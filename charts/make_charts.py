"""Draws every chart in this repository from the CSV files in ../data.

Run: python3 charts/make_charts.py   (standard library only)
"""

import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
WIDTH = 640
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MODES = {
    "light": {"bg": "#ffffff", "ink": "#191919", "muted": "#666666", "grid": "#e4e4e4",
              "CiteNotes": "#257de0", "Simple RAG": "#f47230", "AI alone": "#00b894"},
    "dark": {"bg": "#0d1117", "ink": "#efefef", "muted": "#9c9c9c", "grid": "#2b3038",
             "CiteNotes": "#338ced", "Simple RAG": "#e76624", "AI alone": "#00a888"},
}


def rows(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def pct(v, questions):
    """The files keep 4 decimals. Scores are counted in half points, so go back to the exact
    fraction before rounding: 0.8765 is 74.5 of 85, which is 87.6%, not 87.7%."""
    exact = round(float(v) * 2 * int(questions)) / (2 * int(questions))
    assert abs(exact - float(v)) < 1e-4, (v, questions)
    return f"{exact * 100:.1f}%"


class Chart:
    def __init__(self, c, title, subtitle, height, left, lo=0.0, hi=1.0, right=64):
        self.c, self.left, self.lo, self.hi = c, left, lo, hi
        self.span = WIDTH - left - right
        self.height, self.title = height, title
        self.out = [f'<rect width="{WIDTH}" height="{height}" fill="{c["bg"]}"/>']
        self.text(20, 32, title, size=18, weight=600)
        self.text(20, 54, subtitle, size=13, color="muted")

    def x(self, v):
        return self.left + (float(v) - self.lo) / (self.hi - self.lo) * self.span

    def text(self, x, y, s, size=14, weight=400, color="ink", anchor="start"):
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                        f'fill="{self.c[color]}" text-anchor="{anchor}">{escape(s)}</text>')

    def line(self, x1, y1, x2, y2, color, width=1.0):
        self.out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                        f'stroke="{color}" stroke-width="{width}"/>')

    def axis(self, top, bottom, ticks):
        for t in ticks:
            self.line(self.x(t), top, self.x(t), bottom, self.c["grid"])
            self.text(self.x(t), bottom + 18, f"{t * 100:.0f}%", size=12, color="muted", anchor="middle")

    def bar(self, y, h, v, color, questions, low=None, high=None):
        x0, x1, r, mid = self.x(self.lo), self.x(v), 4, y + h / 2
        self.out.append(f'<path d="M{x0:.1f} {y} H{x1 - r:.1f} Q{x1:.1f} {y} {x1:.1f} {y + r} '
                        f'V{y + h - r} Q{x1:.1f} {y + h} {x1 - r:.1f} {y + h} H{x0:.1f} Z" fill="{color}"/>')
        end = x1
        if low is not None:
            a, b = self.x(low), self.x(high)
            self.line(a, mid, b, mid, self.c["ink"], 1.5)
            for e in (a, b):
                self.line(e, mid - 4, e, mid + 4, self.c["ink"], 1.5)
            end = b
        self.text(end + 8, mid + 5, pct(v, questions), weight=600)

    def legend(self, y, items):
        x = 20
        for name, color in items:
            self.out.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="3" fill="{color}"/>')
            self.text(x + 18, y, name, size=13)
            x += 18 + len(name) * 7.4 + 24

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" width="{WIDTH}" '
                f'height="{self.height}" role="img" aria-label="{escape(self.title)}" font-family="{FONT}">\n'
                + "\n".join(self.out) + "\n</svg>\n")


TICKS = (0, 0.25, 0.5, 0.75, 1.0)


def exam_answers(c):
    data = [r for r in rows("exam-metrics.csv") if r["metric"].startswith("Correct answers")]
    ch = Chart(c, "Correct answers on the held-out exam", "85 questions. Thin lines are 95% intervals.", 238, 116)
    ch.axis(72, 200, TICKS)
    for i, r in enumerate(data):
        y = 82 + i * 40
        ch.text(104, y + 17, r["system"], anchor="end", weight=600 if r["system"] == "CiteNotes" else 400)
        ch.bar(y, 24, r["value"], c[r["system"]], r["questions"], r["low"], r["high"])
    return ch


def exam_types(c):
    data = rows("exam-by-question-type.csv")
    ch = Chart(c, "Correct answers by type of question", "Held-out exam, by how many passages the question needs", 304, 124)
    ch.legend(82, [(s, c[s]) for s in ("AI alone", "Simple RAG", "CiteNotes")])
    ch.axis(98, 266, TICKS)
    for g, kind in enumerate(("Needs one passage", "Needs two passages")):
        part = [r for r in data if r["question_type"] == kind]
        top = 106 + g * 82
        ch.text(112, top + 30, kind.replace("Needs ", "").capitalize(), anchor="end")
        ch.text(112, top + 48, f'{part[0]["questions"]} questions', size=12, color="muted", anchor="end")
        for i, r in enumerate(part):
            ch.bar(top + i * 23, 21, r["correct"], c[r["system"]], r["questions"])
    return ch


def exam_search(c):
    names = ("Needed evidence that reached the AI", "Right passage in the top 5", "Right passage ranked first")
    labels = (("Evidence that", "reached the AI"), ("Right passage", "in the top 5"), ("Right passage", "ranked first"))
    data = rows("exam-metrics.csv")
    ch = Chart(c, "Finding the right passage", "Held-out exam, 85 questions. Thin lines are 95% intervals.", 318, 130)
    ch.legend(82, [(s, c[s]) for s in ("Simple RAG", "CiteNotes")])
    ch.axis(98, 280, TICKS)
    for g, name in enumerate(names):
        top = 108 + g * 58
        for k, part in enumerate(labels[g]):
            ch.text(118, top + 17 + k * 18, part, anchor="end")
        for i, r in enumerate(r for r in data if r["metric"] == name):
            ch.bar(top + i * 23, 21, r["value"], c[r["system"]], r["questions"], r["low"], r["high"])
    return ch


def search_steps(c):
    search = {r["variant"]: r for r in rows("e3-search.csv")}
    rerank = {r["variant"]: r for r in rows("e4-reranking.csv")}
    steps = (("By meaning only", search["dense"]), ("By keyword only", search["keyword"]),
             ("Both, merged", search["hybrid, 20 each, k=60"]), ("Both, then reranked", rerank["MiniLM, 20"]))
    ch = Chart(c, "What each search step adds", "Needed evidence that reached the AI, 34 practice questions, 95% intervals", 278, 172)
    ch.axis(72, 240, TICKS)
    for i, (name, r) in enumerate(steps):
        y = 82 + i * 40
        last = i == len(steps) - 1
        ch.text(160, y + 17, name, anchor="end", weight=600 if last else 400)
        ch.bar(y, 24, r["context_recall"], c["CiteNotes"], r["n"], r["context_recall_low"], r["context_recall_high"])
    return ch


def splitting(c):
    data = {r["variant"]: float(r["context_recall"]) for r in rows("e1b-splitting-full-pipeline.csv")}
    ch = Chart(c, "How to split the pages", "Needed evidence that reached the AI, 34 practice questions. Axis starts at 80%.", 418, 200, 0.80, 1.0, 40)
    ch.legend(82, [("Plain pieces", c["CiteNotes"]), ("With the section title added", c["muted"])])
    ch.axis(98, 380, (0.80, 0.85, 0.90, 0.95, 1.0))
    names = {"fixed": "Fixed size", "recursive": "By paragraph", "structure": "By heading"}
    y = 116
    for strategy, label in names.items():
        for size in (200, 350, 480):
            plain, titled = data[f"{strategy}, {size}, False"], data[f"{strategy}, {size}, True"]
            chosen = strategy == "fixed" and size == 480
            ch.text(188, y + 5, f"{label}, {size} tokens", anchor="end", weight=600 if chosen else 400)
            ch.line(ch.x(min(plain, titled)), y, ch.x(max(plain, titled)), y, c["muted"], 1.5)
            same = plain == titled
            for v, color, dy in ((titled, c["muted"], 5 if same else 0), (plain, c["CiteNotes"], -5 if same else 0)):
                ch.out.append(f'<circle cx="{ch.x(v):.1f}" cy="{y + dy}" r="6" fill="{color}" stroke="{c["bg"]}" stroke-width="2"/>')
            if chosen:
                ch.text(ch.x(plain) + 12, y + 5, "Chosen", size=13, weight=600)
            y += 29
        y += 5
    return ch


if __name__ == "__main__":
    for draw in (exam_answers, exam_types, exam_search, search_steps, splitting):
        for mode, colors in MODES.items():
            (HERE / f"{draw.__name__.replace('_', '-')}-{mode}.svg").write_text(draw(colors).svg())
