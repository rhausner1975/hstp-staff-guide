# Laptop Comparison — client handout

A five-page, print-ready PDF comparing three premium 14-inch Windows laptops for a
clinic purchasing decision, with Canadian pricing and Canadian product links.

- `laptop-comparison.pdf` — the deliverable. US Letter, 5 pages, live hyperlinks.
- `template.html` — the source. All copy, layout and the laptop illustrations.
- `build.py` — generates the QR codes, inlines the fonts, prints to PDF.

## Rebuilding

```
pip install segno
python3 build.py
```

Requires headless Chromium at `/opt/pw-browsers/chromium-1194/chrome-linux/chrome`
and the Inter / Source Serif 4 fonts in `~/.fonts` (see the paths at the top of
`template.html` and `build.py`). Intermediate output lands in `.build/`, which is
ignored.

## Editing the content

Everything the client reads is in `template.html`, in page order — overview,
specification table, machine profiles, decision guide, buy links. Prices appear in
three places (page 1 hero cards, page 2 table, page 5 buy blocks); update all three.
The three product URLs live in `URLS` at the top of `build.py` **and** in the page 5
markup — change both so the QR codes and the printed addresses stay in step.
