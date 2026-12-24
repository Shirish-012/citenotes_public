"""Draws the pipeline and architecture diagrams.

Run: python3 charts/make_diagrams.py   (standard library only)
"""

from html import escape
from pathlib import Path

HERE = Path(__file__).parent
WIDTH = 640
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MODES = {
    "light": {"bg": "#ffffff", "ink": "#191919", "muted": "#5c5c5c", "box": "#eef5fd", "edge": "#9dc8f7", "arrow": "#257de0"},
    "dark": {"bg": "#0d1117", "ink": "#efefef", "muted": "#a6a6a6", "box": "#13233a", "edge": "#1b64be", "arrow": "#519ced"},
}


class Diagram:
    def __init__(self, c, height, label):
        self.c, self.height, self.label = c, height, label
        self.out = [f'<rect width="{WIDTH}" height="{height}" fill="{c["bg"]}"/>']

    def text(self, x, y, s, size=15, weight=400, color="ink", anchor="middle"):
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{self.c[color]}" '
                        f'text-anchor="{anchor}">{escape(s)}</text>')

    def box(self, x, y, w, h, title, *notes):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{self.c["box"]}" '
                        f'stroke="{self.c["edge"]}" stroke-width="1.5"/>')
        top = y + h / 2 - (len(notes) * 18) / 2 + 5
        self.text(x + w / 2, top, title, weight=600)
        for i, note in enumerate(notes):
            self.text(x + w / 2, top + 19 + i * 17, note, size=13, color="muted")

    def arrow(self, *points):
        (x1, y1), (x2, y2) = points[-2], points[-1]
        dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        path = " L".join(f"{x} {y}" for x, y in points[:-1]) + f" L{x2 - dx * 6} {y2 - dy * 6}"
        self.out.append(f'<path d="M{path}" fill="none" stroke="{self.c["arrow"]}" stroke-width="2" stroke-linejoin="round"/>')
        a, b = (x2 - dx * 9 - dy * 5, y2 - dy * 9 - dx * 5), (x2 - dx * 9 + dy * 5, y2 - dy * 9 + dx * 5)
        self.out.append(f'<path d="M{x2} {y2} L{a[0]} {a[1]} L{b[0]} {b[1]} Z" fill="{self.c["arrow"]}"/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" width="{WIDTH}" '
                f'height="{self.height}" role="img" aria-label="{escape(self.label)}" font-family="{FONT}">\n'
                + "\n".join(self.out) + "\n</svg>\n")


def pipeline(c):
    d = Diagram(c, 520, "The CiteNotes pipeline")
    lx, rx, w, h, step = 20, 350, 270, 56, 78
    d.text(lx + w / 2, 28, "When you upload a file", size=16, weight=600)
    d.text(rx + w / 2, 28, "When you ask a question", size=16, weight=600)
    y = [46 + i * step for i in range(6)]
    left = (("Your file", "PDF, PPTX, DOCX, JPG or PNG"), ("Read the text", "OCR for scans and handwriting"),
            ("Split into pieces", "480 tokens, 50 overlap"), ("Embed each piece", "bge-base, 768 dimensions"),
            ("Store and index", "Postgres with pgvector"))
    for i, (title, note) in enumerate(left):
        d.box(lx, y[i], w, h, title, note)
        if i:
            d.arrow((lx + w / 2, y[i - 1] + h), (lx + w / 2, y[i]))
    mid, pad = rx + w / 2, 6
    half = (w - 3 * pad) / 2
    d.out.append(f'<rect x="{rx}" y="{y[1] - pad}" width="{w}" height="{h + 2 * pad}" rx="12" fill="none" '
                 f'stroke="{c["edge"]}" stroke-width="1.5"/>')
    d.box(rx, y[0], w, h, "Your question", "follow-ups are rewritten in full")
    d.box(rx + pad, y[1], half, h, "By meaning", "search, top 20")
    d.box(rx + 2 * pad + half, y[1], half, h, "By keyword", "search, top 20")
    d.box(rx, y[2], w, h, "Merge the two lists", "reciprocal rank fusion, k = 60")
    d.box(rx, y[3], w, h, "Rerank", "MiniLM reads 20, keeps 6")
    d.box(rx, y[4], w, h, "Write the answer", "DeepSeek V3.2, with citations")
    d.box(rx, y[5], w, h, "Check the citations", "find the page behind each one")
    d.arrow((mid, y[0] + h), (mid, y[1] - pad))
    d.arrow((mid, y[1] + h + pad), (mid, y[2]))
    for i in (3, 4, 5):
        d.arrow((mid, y[i - 1] + h), (mid, y[i]))
    d.arrow((lx + w, y[4] + h / 2), (320, y[4] + h / 2), (320, y[1] + h / 2), (rx, y[1] + h / 2))
    return d


def architecture(c):
    d = Diagram(c, 256, "The CiteNotes architecture")
    d.box(20, 20, 140, 70, "Browser")
    d.box(210, 20, 160, 70, "Website", "Next.js on Vercel")
    d.box(420, 20, 200, 70, "API", "FastAPI container", "on Vercel")
    d.arrow((160, 55), (210, 55))
    d.arrow((370, 55), (420, 55))
    parts = (("Database", "Postgres, pgvector", "on Supabase"), ("Private files", "storage", "on Supabase"),
             ("Local models", "embed, rerank, OCR", "in the container"), ("AI models", "DeepSeek, Qwen3-VL", "on Bedrock"))
    for i, (title, *notes) in enumerate(parts):
        x = 20 + i * 152
        d.box(x, 160, 144, 78, title, *notes)
        d.arrow((520, 90), (520, 125), (x + 72, 125), (x + 72, 160))
    return d


if __name__ == "__main__":
    for draw in (pipeline, architecture):
        for mode, colors in MODES.items():
            (HERE / f"{draw.__name__}-{mode}.svg").write_text(draw(colors).svg())
