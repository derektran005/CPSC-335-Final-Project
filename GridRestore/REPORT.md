# CPSC 335 Final Project Report: GridRestore

<!-- Export as PDF named Report_GridRestore_Tran_Majd.pdf. Replace every TODO.
     Timing numbers below came from a test run; rerun them on your own laptop
     and paste your numbers and screenshots before submitting. -->

## 1. Team and project
- **Project option:** GridRestore
- **Student A (Parts 1, 2, 3, 7):** TODO name
- **Student B (Parts 4, 5, 6):** TODO name
- **Why we chose this project:** TODO (2 to 3 sentences in your own words. For example: outages after Santa Ana wind events are a real Southern California problem, and restoration order is a clear case where a priority queue and a knapsack decide who gets power back first.)

## 2. Links
- **Live app (Streamlit Community Cloud):** TODO https://
- **GitHub repository:** https://github.com/derektran005/CPSC-335-Final-Project

## 3. Self-check result
TODO: paste a screenshot of `python check_project.py`. Expected output:

```
PASS          Part 1  build_index
PASS          Part 2  merge_sort, lower_bound
PASS          Part 3  MinHeap
PASS          Part 4  greedy_select
PASS          Part 5  dp_select
PASS          Part 6  bfs_reachable, dijkstra, mst_kruskal
PASS          Part 7  kmp_search
PASS          Part 8  tour_brute_force, tour_heuristic
Rules check:  OK - no built-in shortcuts found
Summary:      8 of 8 parts pass the self-check
```

## 4. Big-O table
n = number of items, C = capacity, V = places, E = links, m = pattern length.

| Part | Function | Time complexity | Why |
|---|---|---|---|
| 1 | build_index | O(n) expected | One pass over the records, and each dict/set lookup and insert is O(1) on average. |
| 2 | merge_sort | O(n log n) | The list is halved about log n times, and each level of recursion does O(n) work merging. |
| 2 | lower_bound | O(log n) | Each step cuts the search range [lo, hi) in half. |
| 3 | MinHeap.push / pop | O(log n) | The heap is a complete binary tree of height log n, and bubbling up or down moves one level per swap. peek is O(1). |
| 4 | greedy_select | O(n log n) | Sorting by value/weight with merge sort dominates; the pass that takes items is O(n). |
| 5 | dp_select | O(n · C) | The table has (n+1)(C+1) cells, each filled in O(1); the walk back is O(n). This is pseudo-polynomial because it depends on the value of C. |
| 6 | bfs_reachable | O(V + E) | Each place enters the queue once and each link is checked a constant number of times. |
| 6 | dijkstra | O((V + E) log V) | Each edge relaxation can push onto the heap, and each push/pop costs O(log V). |
| 6 | mst_kruskal | O(E log E) | Sorting the edges dominates; union-find with path halving and union by rank is nearly O(1) per operation. |
| 7 | kmp_search | O(n + m) | Building the failure table is O(m), and the scan never moves backwards in the text, so it is O(n). |
| 8 | tour_brute_force | O(n! · n) | It tries all n! orders of the stops, and pricing each tour costs O(n). |
| 8 | tour_heuristic | O(n²) + 2-opt passes | Nearest neighbor is O(n²). Each 2-opt pass tries O(n²) reversals; since we recompute the tour cost for each, a pass is O(n³) in our code. The number of passes is small in practice, so it runs in under a millisecond for our sizes. |

## 5. Doubling test (Speed report tab)
TODO: replace with your own run and screenshot.

**merge_sort** (n = list length)

| n | seconds | ratio |
|---|---|---|
| 2,000 | 0.0024 | |
| 4,000 | 0.0052 | 2.13 |
| 8,000 | 0.0110 | 2.13 |
| 16,000 | 0.0246 | 2.24 |
| 32,000 | 0.0524 | 2.13 |

The ratio stays a little above 2. That matches O(n log n): doubling n doubles the n part, and log n also grows a little (for example log₂ 16000 / log₂ 8000 ≈ 1.07, and 2 × 1.07 ≈ 2.15). A quadratic sort would show about 4.

**dp_select** (40 items, n = capacity C)

| C | seconds | ratio |
|---|---|---|
| 250 | 0.0008 | |
| 500 | 0.0018 | 2.31 |
| 1,000 | 0.0039 | 2.16 |
| 2,000 | 0.0079 | 2.05 |
| 4,000 | 0.0166 | 2.11 |

With the number of items fixed, the table has 41 × (C+1) cells, so time should grow linearly in C. The ratio of about 2 confirms O(n · C). The first ratio is a bit higher because at tiny sizes fixed overhead (building lists, Python function calls) is a larger share of the time.

## 6. Greedy vs dynamic programming
Setting: crew shift of **8 hours**, the 30 highest-priority outages as candidates (the app's defaults).

| | Outages chosen | Hours used | Restoration points |
|---|---|---|---|
| Greedy | OUT-1019, OUT-1022, OUT-1015, OUT-1004, OUT-1016 | 8 | **1847** |
| DP | OUT-1028, OUT-1019, OUT-1015 | 8 | **1974** |

DP gains **127 points**. Both keep OUT-1019 and OUT-1015. The difference is the last 3 hours. Greedy ranks by points per hour, so it grabs three 1-hour jobs with high ratios (OUT-1022 at 354 points, then OUT-1004 at 14 and OUT-1016 at 8) for 376 points. Once those are in, OUT-1028, the 3-hour hospital repair worth 503 points (about 168 per hour), no longer fits. Greedy never undoes a choice, so it cannot see that giving up those three small jobs (376 points) would free exactly the 3 hours the 503-point hospital job needs. DP computes the best value for every capacity from 0 to 8 hours, so it compares both options for those 3 hours and keeps the hospital.

## 7. The NP-hard part
TODO: rerun on your laptop (Crew route tab, add stops one at a time) and update.

| Stops | Brute force | Heuristic | Brute force cost | Heuristic cost |
|---|---|---|---|---|
| 7 | 0.004 s | < 0.001 s | 63 min | 63 min |
| 8 | 0.039 s | < 0.001 s | 94 min | 94 min |
| 9 | 0.378 s | < 0.001 s | 94 min | 94 min |
| 10 | 3.99 s | < 0.001 s | 115 min | 115 min |

- **Up to how many stops does brute force finish in under 5 seconds?** 10 stops (about 4 seconds). Each extra stop multiplies the time by the number of stops, so 11 stops would take about 44 seconds.
- **How far was the heuristic from the exact answer?** It usually matches. One case where it does not: stops Woods Ave, Chapman Park, Raymond Grove, Commonwealth, Coyote Hills, Amerige and Harbor Heights. The heuristic found **110 min** and brute force found **102 min**, so it was 8 minutes (about 7.8%) worse. Nearest neighbor made an early choice that looked cheap but forced a long leg later, and 2-opt got stuck in a local minimum where no single segment reversal helped.
- **Why can't we use brute force for 50 stops?** 49! is about 6 × 10⁶², so even checking a billion tours per second would take far longer than the age of the universe. TSP is NP-hard, so no known algorithm finds the exact best tour in polynomial time; for large inputs we accept a fast heuristic that is close to optimal.

## 8. Limitations
1. **Repair times and priorities are fixed estimates.** The simulated data gives each outage a set number of hours and points, but real repair times are uncertain and new outages arrive during a shift. The plan is computed once and does not update.
2. **One crew, static roads.** The shift plan and route are for a single crew, and drive times do not change with traffic or with roads that are themselves blocked by the storm. Splitting outages across several crews is a harder problem that the app does not solve.

## 9. Contributions
- **TODO name (Student A):** TODO 2 to 3 sentences on what you built and tested.
- **TODO name (Student B):** TODO 2 to 3 sentences on what you built and tested.
