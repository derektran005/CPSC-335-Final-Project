import random
import time
from core import tour_brute_force, tour_heuristic

# Generate a reproducible distance matrix
def generate_distances(locations):
    rng = random.Random(42)
    dist = {}

    for a in locations:
        dist[a] = {}
        for b in locations:
            if a == b:
                dist[a][b] = 0
            else:
                dist[a][b] = rng.randint(5, 100)

    return dist


start = "Start"

print("TSP Brute Force Benchmark")
print("-" * 45)

for num_stops in range(1, 15):
    stops = [f"Stop{i}" for i in range(1, num_stops + 1)]
    locations = [start] + stops
    dist = generate_distances(locations)

    # Measure brute-force execution time
    start_time = time.perf_counter()
    exact_order, exact_cost = tour_brute_force(start, stops, dist)
    brute_time = time.perf_counter() - start_time

    # Measure heuristic execution time
    start_time = time.perf_counter()
    heuristic_order, heuristic_cost = tour_heuristic(start, stops, dist)
    heuristic_time = time.perf_counter() - start_time

    # Calculate how far the heuristic is from the exact answer
    difference = heuristic_cost - exact_cost
    percentage = (difference / exact_cost) * 100 if exact_cost else 0

    print(f"\nStops: {num_stops}")
    print(f"Brute Force: {brute_time:.6f} seconds")
    print(f"Heuristic:   {heuristic_time:.6f} seconds")
    print(f"Exact Cost:  {exact_cost}")
    print(f"Heuristic Cost: {heuristic_cost}")
    print(f"Difference:  {difference} ({percentage:.2f}%)")

    if brute_time >= 5:
        print("\nBrute force exceeded 5 seconds.")
        break   