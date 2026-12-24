"""Assemble docs/index.html: one file, no network, ready for GitHub Pages."""
from pathlib import Path
W = Path(__file__).parent; S = W / "src"
rd = lambda p: p.read_text(encoding="utf-8")
h = rd(S / "page.html")
for tag, txt in {"FONTS": rd(S / "fonts.css"), "STYLE": rd(S / "style.css"), "DATA": "const R=" + rd(W.parent / "kitchen" / "recipes.json") + ";",
                 "ENGINE": rd(W / "engine.js"), "APP": rd(S / "app.js")}.items():
    h = h.replace(f"/*{tag}*/", txt, 1)
(W.parent / "docs" / "index.html").write_text(h, encoding="utf-8")
