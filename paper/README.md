# NSysS 2026 submission — LaTeX source

ACM `sigconf` paper built from the repository's two coordination-network rosters.

## Files

| File | Purpose |
|---|---|
| `main.tex` | The paper. Currently set to **double-blind submission** mode. |
| `refs.bib` | 26 references, formatted by `ACM-Reference-Format`. |
| `analysis.py` | Reproduces every number and figure in the paper from the CSV rosters. |
| `figures/*.pdf` | Vector figures written by `analysis.py`. |
| `results.json` | All computed metrics, written by `analysis.py`. |
| `main.pdf` | Last compiled output — 6 pages of body + 1 page of references. |

## Building

Overleaf: upload `main.tex`, `refs.bib` and `figures/`, pick the *ACM Conference
Proceedings* template so `acmart.cls` is available, and compile with pdfLaTeX.

Locally, with any TeX distribution that ships `acmart`:

```bash
latexmk -pdf main.tex
```

`tectonic main.tex` also works and pulls `acmart.cls` and
`ACM-Reference-Format.bst` on demand — no local TeX installation needed.

## Regenerating the analysis

```bash
pip install pandas networkx numpy matplotlib
python analysis.py
```

This rewrites `figures/` and `results.json` and prints every statistic quoted in
the paper, including the Section 5 intervention numbers. The script is seeded,
so results are reproducible.

## Page budget

The NSysS 2026 CFP asks for **6–8 double-column pages including references**.
This build is 7 pages: body ends at the foot of page 6, references occupy
page 7. Text was fitted to that break, so any edit to the body may push the
conclusion onto page 7 — recompile and check where `REFERENCES` starts.

## Switching to camera-ready

1. In `main.tex`, change

   ```latex
   \documentclass[sigconf,anonymous,review]{acmart}
   ```

   to `\documentclass[sigconf]{acmart}`.
2. Uncomment the author block below `\title{...}` and fill in the real names,
   affiliation and e-mail addresses.
3. Uncomment the `\renewcommand{\partnerorg}{...}` line to restore the partner
   organisation's real name.
4. Nothing to do for the repository URL — see below.
5. Replace the `\setcopyright{none}` / `\settopmatter{printacmref=false}` lines
   and the empty `\acmDOI` / `\acmISBN` with the values ACM sends with the
   acceptance notice, and delete
   `\renewcommand\footnotetextcopyrightpermission[1]{}`.

Dropping `review` removes the line numbers, which frees roughly half a column —
expect the layout to shift and re-check the page count.

## Repository URL in the paper

`\repourl` in the preamble holds

```
https://github.com/Rahuldrabit/NetworkInAIDTeam_network_science_graph
```

and the Reproducibility footnote (§3.5) prints it through `\repofootnote`, which
keys off `acmart`'s own `anonymous` flag:

- **submission** (`anonymous` set) — prints "Repository link withheld for
  double-blind review", and the URL appears nowhere in the PDF;
- **camera-ready** (`anonymous` dropped) — prints the live link.

Both modes are verified to compile at 7 pages. The URL identifies the authors,
so leave the conditional in place for the CMT upload; the CFP requires that "no
author name should appear in the submitted papers", and a personal GitHub
account is an author name by another route. If you want the artifact cited in
the *submitted* PDF, mirror the repository through an anonymising proxy such as
<https://anonymous.4open.science> and put that URL in the `\if@ACM@anonymous`
branch — do not simply delete the conditional.

## Notes on the analysis

Numbers differ from the earlier IEEE-format draft in three deliberate ways.

- **Two self-loops** in the rehabilitation roster are dropped, so that phase has
  79 arcs / 65 undirected edges rather than 81.
- **Both graph views are reported.** The earlier draft's Table 1 was the
  rehabilitation network's *undirected* projection only; the directed statistics
  (path length, diameter, reciprocity, strong connectivity) are new and are less
  favourable.
- **The small-world claim is reversed.** Against size- and degree-matched nulls,
  σ ≈ 1.2–1.4 and ω < 0, so neither network is small-world. The earlier
  comparison against the Sidr 2007 network compared raw C and L across an
  order-of-magnitude density difference, which is not a valid comparison.

The degree-preserving null uses double-edge swapping, not stub matching: at
these densities a simplified configuration model loses ~24% of its edges to
self-loops and multi-edges, which deflates its clustering and inflates γ.
