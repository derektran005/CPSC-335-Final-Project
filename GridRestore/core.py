"""
core.py - THE ALGORITHM ENGINE  (CPSC 335 Final Project)

This is the file you complete. Every project option (GridRestore, ShipSmart,
BloodLink) uses these SAME functions, so the app works as soon as they do.

    Part 1  build_index                      hash table + duplicate check
    Part 2  merge_sort, lower_bound          divide & conquer sort, binary search
    Part 3  MinHeap                          priority queue
    Part 4  greedy_select                    greedy algorithm
    Part 5  dp_select                        dynamic programming (0/1 knapsack)
    Part 6  bfs_reachable, dijkstra, mst_kruskal   graph algorithms
    Part 7  kmp_search                       string matching
    Part 8  tour_brute_force, tour_heuristic an NP-hard problem (TSP)

RULES (checked by check_project.py):
  * Write the algorithms yourself. Inside this file do NOT use:
    sorted(), .sort(), heapq, bisect, str.find(), str.index(), str.count(), re.
  * dict, set, list, collections.deque and itertools.permutations ARE allowed.
  * Do not change any function name or its inputs/outputs. The app and the
    tests depend on them.

Run  python check_project.py  to see which parts pass.
"""

from collections import deque
from itertools import permutations
import time


# =====================================================================
# PART 1 - Hash table lookup                              (Weeks 2, 11)
# =====================================================================
def build_index(records, key):
    """Index records by record[key] and find duplicate keys.

    records : list of dicts, e.g. [{"id": "A", ...}, {"id": "B", ...}]
    key     : the field to index by, e.g. "id"

    Return (index, duplicates)
      index      : dict  key value -> record   (keep the FIRST record seen)
      duplicates : list of key values seen more than once, in the order found

    Example: records with ids A, B, A  ->  ({"A": ..., "B": ...}, ["A"])
    Target: expected O(n) time.
    """
    index = {}
    duplicates = []
    duplicate_set = set()     # O(1) check so each duplicate is listed only once

    for record in records:
        value = record[key]
        if value in index:
            # Seen before: keep the first record, just note the duplicate key.
            if value not in duplicate_set:
                duplicates.append(value)
                duplicate_set.add(value)
        else:
            index[value] = record

    return index, duplicates


# =====================================================================
# PART 2 - Merge sort and binary search                        (Week 4)
# =====================================================================
def merge_sort(items, key=lambda x: x):
    """Return a NEW list with the items sorted by key(item), smallest first.

    Must be STABLE: items with equal keys keep their original order.
    Steps: 1) a list of 0 or 1 items is already sorted
           2) split in half and merge_sort each half (recursion)
           3) merge the two sorted halves: repeatedly take the smaller front item
              (when the keys are equal, take from the LEFT half -> stable)
    Target: O(n log n).
    """
    n = len(items)
    if n <= 1:
        return list(items)    # base case: copy so we always return a NEW list

    # Divide: sort each half recursively.
    mid = n // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)

    # Conquer: merge the two sorted halves.
    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # "<=" takes from the left half on ties, which keeps the sort stable.
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # One half is used up; copy whatever is left of the other.
    while i < len(left):
        merged.append(left[i])
        i += 1

    while j < len(right):
        merged.append(right[j])
        j += 1

    return merged


def lower_bound(sorted_items, target, key=lambda x: x):
    """Binary search on a list already sorted by key.

    Return the FIRST index i where key(sorted_items[i]) >= target.
    If every item is smaller than target, return len(sorted_items).

    Example: [1, 3, 3, 5, 9] with target 3 -> 1,  target 4 -> 3,  target 10 -> 5
    Target: O(log n).  Keep two pointers lo, hi and halve the range each step.
    """
    # Invariant: the answer is always in the range [lo, hi].
    lo = 0
    hi = len(sorted_items)

    while lo < hi:
        mid = (lo + hi) // 2
        if key(sorted_items[mid]) < target:
            lo = mid + 1      # mid is too small, so the answer is to its right
        else:
            hi = mid          # mid could be the answer; keep it in range

    return lo


# =====================================================================
# PART 3 - Priority queue (binary min-heap)                    (Week 11)
# =====================================================================
class MinHeap:
    """A binary min-heap of (priority, item) pairs stored in a Python list.

    The SMALLEST priority comes out first. Priorities may be numbers or tuples.
    When two priorities are equal, the item pushed FIRST comes out first.
    Hint: store entries as (priority, counter, item) and compare (priority, counter).

    For index i: parent = (i - 1) // 2, children = 2*i + 1 and 2*i + 2.
    """

    def __init__(self):
        self._a = []          # the heap array
        self._count = 0       # insertion counter for tie-breaking

    def __len__(self):
        return len(self._a)

    def push(self, priority, item):
        """Add an item. Append at the end, then 'bubble up'. O(log n)."""
        # The counter breaks ties (first pushed comes out first) and means we
        # never have to compare the items themselves, which may be dicts.
        entry = (priority, self._count, item)
        self._count += 1
        self._a.append(entry)

        # Bubble up: swap with the parent while the new entry is smaller.
        child = len(self._a) - 1
        while child > 0:
            parent = (child - 1) // 2
            if self._a[parent][:2] <= self._a[child][:2]:
                break         # heap order restored
            self._a[parent], self._a[child] = self._a[child], self._a[parent]
            child = parent

    def peek(self):
        """Return (priority, item) with the smallest priority without removing it.
        Raise IndexError if the heap is empty. O(1)."""
        if not self._a:
            raise IndexError("peek from empty MinHeap")
        priority, _, item = self._a[0]
        return priority, item

    def pop(self):
        """Remove and return (priority, item) with the smallest priority.
        Move the last entry to the top, then 'bubble down'.
        Raise IndexError if the heap is empty. O(log n)."""
        if not self._a:
            raise IndexError("pop from empty MinHeap")

        root = self._a[0]
        last = self._a.pop()

        # Move the last entry to the top, then bubble it down.
        if self._a:
            self._a[0] = last
            parent = 0
            size = len(self._a)

            while True:
                left = 2 * parent + 1
                right = left + 1
                smallest = parent

                # Find the smallest of the parent and its (up to two) children.
                if left < size and self._a[left][:2] < self._a[smallest][:2]:
                    smallest = left
                if right < size and self._a[right][:2] < self._a[smallest][:2]:
                    smallest = right

                if smallest == parent:
                    break     # parent is smaller than both children: done

                self._a[parent], self._a[smallest] = self._a[smallest], self._a[parent]
                parent = smallest

        priority, _, item = root
        return priority, item


# =====================================================================
# PART 4 - Greedy                                               (Week 5)
# =====================================================================
def greedy_select(items, capacity):
    """Greedy choice: best value per unit of weight first.

    items    : list of dicts {"id": ..., "weight": positive int, "value": number}
    capacity : int, the most total weight you may take

    1) order the items by value / weight, highest first (use YOUR merge_sort;
       equal ratios keep their original order)
    2) walk that order and take every item that still fits

    Return (chosen_ids, total_value, total_weight), chosen_ids in the order taken.
    Target: O(n log n).
    """
    # Negate the ratio so our ascending merge_sort gives highest ratio first.
    # merge_sort is stable, so equal ratios stay in their original order.
    ranked = merge_sort(items, key=lambda item: -(item["value"] / item["weight"]))

    chosen_ids = []
    total_value = 0
    total_weight = 0

    # Take every item that still fits. Greedy never goes back on a choice.
    for item in ranked:
        weight = item["weight"]
        if total_weight + weight <= capacity:
            chosen_ids.append(item["id"])
            total_weight += weight
            total_value += item["value"]

    return chosen_ids, total_value, total_weight


# =====================================================================
# PART 5 - Dynamic programming: 0/1 knapsack                (Weeks 6-7)
# =====================================================================
def dp_select(items, capacity):
    """Same input and output as greedy_select, but always the BEST total value.

    Table: best[i][c] = best value using only the first i items with capacity c
      best[0][c] = 0
      best[i][c] = best[i-1][c]                                  (skip item i)
                   or best[i-1][c - w] + v   if w <= c           (take item i)
    Then walk back from best[n][capacity] to find which items were taken.

    Return (chosen_ids, total_value, total_weight). chosen_ids in the same order
    as the items list. Target: O(n * capacity) time.
    """
    n = len(items)
    capacity = max(0, capacity)   # a negative capacity means nothing fits

    # best[i][c] = best value using the first i items with capacity c.
    best = [[0 for _ in range(capacity + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        weight = items[i - 1]["weight"]
        value = items[i - 1]["value"]

        for c in range(capacity + 1):
            best[i][c] = best[i - 1][c]               # option 1: skip item i
            if weight <= c:                           # option 2: take item i
                take_value = best[i - 1][c - weight] + value
                if take_value > best[i][c]:
                    best[i][c] = take_value

    # Walk back from best[n][capacity]: if the value changed at row i,
    # item i must have been taken, so subtract its weight and keep going.
    chosen_indices = []
    c = capacity
    for i in range(n, 0, -1):
        if best[i][c] != best[i - 1][c]:
            chosen_indices.append(i - 1)
            c -= items[i - 1]["weight"]

    chosen_indices.reverse()      # walked backwards, so flip to list order
    chosen_ids = [items[i]["id"] for i in chosen_indices]
    total_weight = sum(items[i]["weight"] for i in chosen_indices)
    total_value = sum(items[i]["value"] for i in chosen_indices)

    return chosen_ids, total_value, total_weight


# =====================================================================
# PART 6 - Graphs                                           (Weeks 9-10)
# graph format: dict  node -> list of (neighbor, weight), undirected
# =====================================================================
def bfs_reachable(graph, start, blocked_edge=None):
    """Breadth-first search from start.

    blocked_edge : None, or a pair (u, v) that may NOT be used in either
                   direction (for example a broken line or a closed road).

    Return a dict  node -> number of hops from start  for every reachable node
    (start itself has 0). Use collections.deque as the queue. Target: O(V + E).
    """
    distances = {start: 0}        # doubles as the "visited" set
    queue = deque([start])        # FIFO queue: explores level by level

    while queue:
        current = queue.popleft()

        for neighbor, _weight in graph.get(current, []):
            # Skip the broken edge in either direction (the graph is undirected).
            if blocked_edge is not None:
                u, v = blocked_edge
                if (current == u and neighbor == v) or (current == v and neighbor == u):
                    continue

            # First time we reach a node is by the fewest hops.
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

    return distances


def dijkstra(graph, start):
    """Shortest paths from start (all weights >= 0). Use YOUR MinHeap.

    Return (dist, prev)
      dist[node] : length of the shortest path from start
      prev[node] : the node just before it on that path (prev[start] = None)
    Only reachable nodes appear in dist and prev. Target: O((V + E) log V).
    """
    dist = {start: 0}
    prev = {start: None}
    heap = MinHeap()
    heap.push(0, start)

    while len(heap) > 0:
        current_distance, current = heap.pop()

        # Lazy deletion: skip stale heap entries for nodes we already improved.
        if current_distance != dist.get(current):
            continue

        for neighbor, weight in graph.get(current, []):
            if weight < 0:
                raise ValueError("Dijkstra requires non-negative edge weights")

            # Relax the edge: is going through `current` a shorter way?
            new_distance = current_distance + weight
            if neighbor not in dist or new_distance < dist[neighbor]:
                dist[neighbor] = new_distance
                prev[neighbor] = current
                heap.push(new_distance, neighbor)

    return dist, prev


def path_to(prev, target):
    """GIVEN (do not change). Rebuild the path start -> target from prev."""
    if target not in prev:
        return []
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    path.reverse()
    return path


def mst_kruskal(nodes, edges):
    """Minimum spanning tree with Kruskal's algorithm + union-find.

    nodes : list of node ids
    edges : list of (u, v, cost)

    Sort the edges by cost (YOUR merge_sort), then add each edge whose ends are
    in different components. Return (tree_edges, total_cost), tree_edges as
    (u, v, cost) in the order added. Target: O(E log E).
    """
    # Union-find: every node starts in its own component.
    parent = {}
    rank = {}

    for node in nodes:
        parent[node] = node
        rank[node] = 0
    for u, v, _cost in edges:     # in case an edge names a node not in `nodes`
        if u not in parent:
            parent[u] = u
            rank[u] = 0
        if v not in parent:
            parent[v] = v
            rank[v] = 0

    def find(node):
        # Follow parents to the root; path halving keeps the trees short.
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(u, v):
        root_u = find(u)
        root_v = find(v)

        if root_u == root_v:
            return False      # same component: this edge would make a cycle

        # Union by rank: hang the shorter tree under the taller one.
        if rank[root_u] < rank[root_v]:
            parent[root_u] = root_v
        elif rank[root_u] > rank[root_v]:
            parent[root_v] = root_u
        else:
            parent[root_v] = root_u
            rank[root_u] += 1

        return True

    # Cheapest edges first; keep an edge only if it joins two components.
    ordered_edges = merge_sort(edges, key=lambda edge: edge[2])
    tree_edges = []
    total_cost = 0

    for u, v, cost in ordered_edges:
        if union(u, v):
            tree_edges.append((u, v, cost))
            total_cost += cost
            if len(tree_edges) == len(parent) - 1:
                break         # a spanning tree on V nodes has V - 1 edges

    return tree_edges, total_cost


# =====================================================================
# PART 7 - String matching                                     (Week 12)
# =====================================================================
def kmp_search(text, pattern):
    """Knuth-Morris-Pratt. Return a list of EVERY start index where pattern
    occurs in text, overlapping matches included. Empty pattern -> [].

    Example: kmp_search("aaaa", "aa") -> [0, 1, 2]
    1) build the failure table: fail[i] = length of the longest proper prefix of
       pattern[:i+1] that is also a suffix of it
    2) scan the text once, never moving backwards in the text
    Target: O(n + m).  Do not use str.find, str.index, `in` on strings, or re.
    """
    if pattern == "":
        return []

    # Step 1: failure table. prefix_length = length of the current matched
    # prefix that is also a suffix.
    m = len(pattern)
    fail = [0] * m
    prefix_length = 0
    i = 1

    while i < m:
        if pattern[i] == pattern[prefix_length]:
            prefix_length += 1
            fail[i] = prefix_length
            i += 1
        elif prefix_length > 0:
            prefix_length = fail[prefix_length - 1]   # fall back, don't move i
        else:
            fail[i] = 0
            i += 1

    # Step 2: scan the text. text_index only moves forward, so this is O(n).
    matches = []
    text_index = 0
    pattern_index = 0

    while text_index < len(text):
        if text[text_index] == pattern[pattern_index]:
            text_index += 1
            pattern_index += 1

            if pattern_index == m:
                matches.append(text_index - m)
                # Keep the overlap so matches like "aa" in "aaaa" are all found.
                pattern_index = fail[pattern_index - 1]
        elif pattern_index > 0:
            # Mismatch: reuse what we already matched instead of re-reading text.
            pattern_index = fail[pattern_index - 1]
        else:
            text_index += 1

    return matches


# =====================================================================
# PART 8 - An NP-hard problem: the shortest tour (TSP)          (Week 14)
# dist format: dist[a][b] = travel cost from place a to place b
# =====================================================================
def tour_cost(order, dist):
    """GIVEN (do not change). Cost of order[0] -> ... -> order[-1] -> order[0]."""
    return sum(dist[order[i]][order[(i + 1) % len(order)]] for i in range(len(order)))


def tour_brute_force(start, stops, dist):
    """EXACT answer: try every order of the stops (itertools.permutations).

    Each tour begins at start, visits every stop once, and returns to start.
    Return (order, cost) where order is a list beginning with start
    (do not repeat start at the end). If stops is empty return ([start], 0).
    Target: O(n!) - only for about 9 stops or fewer.
    """
    if not stops:
        return [start], 0

    best_order = None
    best_cost = None

    # Try all n! orders of the stops; start is fixed so we don't count
    # the same loop starting at a different place.
    for arrangement in permutations(stops):
        order = [start] + list(arrangement)
        cost = tour_cost(order, dist)

        if best_cost is None or cost < best_cost:
            best_order = order
            best_cost = cost

    return best_order, best_cost


def tour_heuristic(start, stops, dist):
    """FAST answer: nearest neighbor, then 2-opt improvement.

    1) nearest neighbor: from start, always go to the closest unvisited stop
    2) 2-opt: try reversing every segment order[i..j] (i >= 1, so start stays
       first); keep a reversal if it makes the tour shorter; repeat until no
       reversal helps
    Return (order, cost) in the same format as tour_brute_force.
    """
    if not stops:
        return [start], 0

    # Step 1: nearest neighbor builds a quick starting tour.
    unvisited = list(stops)
    order = [start]
    current = start

    while unvisited:
        nearest_index = 0
        nearest_cost = dist[current][unvisited[0]]

        for i in range(1, len(unvisited)):
            candidate_cost = dist[current][unvisited[i]]
            if candidate_cost < nearest_cost:
                nearest_cost = candidate_cost
                nearest_index = i

        current = unvisited.pop(nearest_index)
        order.append(current)

    # Step 2: 2-opt. Reversing order[i..j] swaps two edges of the tour; that
    # removes crossings. Take the first reversal that helps and start over.
    # i starts at 1 so start stays first.
    improved = True
    while improved:
        improved = False
        current_cost = tour_cost(order, dist)

        for i in range(1, len(order) - 1):
            for j in range(i + 1, len(order)):
                candidate = order[:i] + list(reversed(order[i:j + 1])) + order[j + 1:]
                candidate_cost = tour_cost(candidate, dist)

                if candidate_cost < current_cost:
                    order = candidate
                    improved = True
                    break
            if improved:
                break

    return order, tour_cost(order, dist)


# =====================================================================
# GIVEN - timing helper for the speed report               (Weeks 3, 13)
# =====================================================================
def time_it(func, *args, repeat=3):
    """GIVEN (do not change). Best wall-clock time in seconds over `repeat` runs."""
    best = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        func(*args)
        t = time.perf_counter() - t0
        best = t if best is None or t < best else best
    return best
