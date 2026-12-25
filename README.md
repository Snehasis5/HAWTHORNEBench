# HawthorneBench project page

Served by GitHub Pages from the `gh-pages` branch.

- `index.html`: the page (generated; edit `src/template.html` and run `python3 src/build.py`).
- `viewer/`: the HawthorneBench trace viewer with all 42 `bench_v2` traces (7 models x 2 seeds x 3 conditions), copied from `results/bench_v2/*/traces/` on `main`.
- `assets/`: paper PDF, figures, logos, demo clip.

To add the YouTube video or the arXiv link, set `YOUTUBE_ID` / `ARXIV_URL` near the top of the script in `src/template.html`, then rebuild.
