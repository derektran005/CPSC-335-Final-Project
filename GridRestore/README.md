# GridRestore ⚡

**A power restoration planner for after a Southern California windstorm.** When outages pile up across a city, GridRestore decides which ones a crew fixes first, plans a crew's shift for the most impact, finds which homes go dark when a line breaks, flags urgent customer texts, and routes a crew through its jobs. Every decision runs on an algorithm we wrote from scratch in Python.

**Live app:** https://YOUR-APP.streamlit.app  <!-- TODO: paste your Streamlit link -->

![GridRestore screenshot](docs/screenshot.png)  <!-- TODO: add a screenshot at docs/screenshot.png -->

Built for CPSC 335 Algorithm Engineering at Cal State Fullerton (Fall 2026) by Derek Tran and Darius Majd. All data is simulated.

## What it does

| Tab | Real-world question | Algorithm | Time |
|---|---|---|---|
| 1 · Records & lookup | Look up a customer meter instantly and catch duplicate reports | Hash table (`build_index`) | O(n) |
| 2 · Sort & search | Order outages by report time and find the first one after a given time | Merge sort + binary search | O(n log n), O(log n) |
| 3 · Priority queue | Dispatch queue: hospitals and fire stations first | Binary min-heap | O(log n) per push/pop |
| 4 · Crew shift plan | Pick outages for an 8-hour shift for the most restoration points | Greedy vs 0/1 knapsack DP | O(n log n) vs O(n·C) |
| 5 · Graphs | Fastest crew route, the cheapest network, which places go dark if a line breaks | Dijkstra, Kruskal MST, BFS | O((V+E) log V), O(E log E), O(V+E) |
| 6 · Message scan | Flag texts mentioning "sparking", "line down", etc. | Knuth-Morris-Pratt | O(n + m) |
| 7 · Crew route | Shortest loop through a crew's outages (TSP) | Brute force vs nearest neighbor + 2-opt | O(n!) vs ≈O(n²) per pass |
| 8 · Speed report | Does the measured time match the Big-O? | Doubling test | |

All algorithms live in [`core.py`](core.py) and use no built-in shortcuts (`sorted`, `heapq`, `bisect`, `re`, `str.find`, etc.).

## Highlights

- **Greedy vs DP:** at the default 8-hour shift, greedy earns 1847 restoration points while DP earns 1974. Greedy fills the shift with quick, high-ratio jobs and has no room left for the 3-hour hospital repair.
- **NP-hard in practice:** brute force on 10 stops takes about 4 seconds (3.6 million orders), while the heuristic takes under a millisecond and usually finds the same tour.

## Run it locally

Requires Python 3.10 or newer.

```
pip install -r requirements.txt
streamlit run app.py          # opens the app in your browser
python check_project.py       # self-check of every part
python main.py --demo         # every part, printed in the terminal
python -m pytest -q           # public tests
```

On Mac use `pip3` / `python3`. If `streamlit` is not found, use `python -m streamlit run app.py`.

## Project layout

| File | Purpose |
|---|---|
| `core.py` | The algorithm engine (Parts 1 to 8) |
| `app.py` | Streamlit app, one tab per part |
| `theme.py`, `glue.py` | Project data mapping and helpers |
| `main.py` | Terminal demo |
| `check_project.py`, `tests/` | Self-check and tests |
| `data/outages.json` | Simulated outage data |
