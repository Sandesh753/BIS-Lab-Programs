import random
import math

# Delivery network coordinates: (x, y) in kilometers
locations = {
    'Warehouse': (0, 0),
    'Stop_A': (2, 6),
    'Stop_B': (5, 2),
    'Stop_C': (8, 7),
    'Stop_D': (6, 11),
    'Stop_E': (1, 10)
}

stops = ['Stop_A', 'Stop_B', 'Stop_C', 'Stop_D', 'Stop_E']

def distance(loc1, loc2):
    x1, y1 = locations[loc1]
    x2, y2 = locations[loc2]
    return math.hypot(x2 - x1, y2 - y1)

def calculate_route_distance(route):
    # Starts at Warehouse, visits all stops in sequence, and returns to Warehouse
    total_dist = distance('Warehouse', route[0])
    for i in range(len(route) - 1):
        total_dist += distance(route[i], route[i + 1])
    total_dist += distance(route[-1], 'Warehouse')
    return total_dist

def levy_flight_step(route):
    """
    Simulates Lévy flight exploration on discrete delivery sequences:
    - Small steps (frequent): swap two adjacent or nearby stops
    - Large steps (occasional heavy-tailed jumps): reverse a sub-route (2-opt move)
    """
    new_route = route.copy()
    # Lévy-like heavy-tailed step size generation (Mantegna's algorithm approximation)
    beta = 1.5
    sigma = (math.gamma(1 + beta) * math.sin(math.pi * beta / 2) /
             (math.gamma((1 + beta) / 2) * beta * (2 ** ((beta - 1) / 2)))) ** (1 / beta)
    u = random.gauss(0, sigma)
    v = random.gauss(0, 1)
    step_magnitude = abs(u / (abs(v) ** (1 / beta)))

    if step_magnitude < 1.5:
        # Local exploration: swap two delivery stops
        i, j = random.sample(range(len(new_route)), 2)
        new_route[i], new_route[j] = new_route[j], new_route[i]
    else:
        # Long-distance Lévy jump: invert a sub-segment of the delivery tour
        i, j = sorted(random.sample(range(len(new_route)), 2))
        new_route[i:j + 1] = reversed(new_route[i:j + 1])

    return new_route

def cuckoo_delivery_routing(num_nests=15, pa=0.25, iterations=5):
    # Initialize host nests with random delivery stop permutations
    nests = [random.sample(stops, len(stops)) for _ in range(num_nests)]
    distances = [calculate_route_distance(r) for r in nests]

    best_idx = distances.index(min(distances))
    best_route = nests[best_idx].copy()
    best_distance = distances[best_idx]

    for iteration in range(iterations):
        # 1. Generate a new cuckoo solution via Lévy flight from a random nest
        i = random.randrange(num_nests)
        cuckoo_route = levy_flight_step(nests[i])
        cuckoo_dist = calculate_route_distance(cuckoo_route)

        # 2. Choose a random host nest j and replace if the cuckoo route is shorter
        j = random.randrange(num_nests)
        if cuckoo_dist < distances[j]:
            nests[j] = cuckoo_route
            distances[j] = cuckoo_dist

        # 3. Abandon a fraction (pa) of the worst routes and build new ones
        ranked_indices = sorted(range(num_nests), key=lambda k: distances[k], reverse=True)
        num_abandoned = max(1, int(pa * num_nests))

        for idx in ranked_indices[:num_abandoned]:
            nests[idx] = random.sample(stops, len(stops))
            distances[idx] = calculate_route_distance(nests[idx])

        # Track iteration and global best delivery routes
        iter_best_idx = distances.index(min(distances))
        iter_best_route = nests[iter_best_idx]
        iter_best_dist = distances[iter_best_idx]

        if iter_best_dist < best_distance:
            best_distance = iter_best_dist
            best_route = iter_best_route.copy()

        full_iter_tour = ['Warehouse'] + iter_best_route + ['Warehouse']
        print("Iteration:", iteration + 1)
        print("Best Delivery Route:", " -> ".join(full_iter_tour))
        print(f"Iteration Distance: {iter_best_dist:.2f} km")
        print(f"Global Min Distance: {best_distance:.2f} km")
        print()

    final_tour = ['Warehouse'] + best_route + ['Warehouse']
    print("========== OPTIMAL DELIVERY ROUTE ==========")
    print("Optimal Route:", " -> ".join(final_tour))
    print(f"Minimum Total Distance: {best_distance:.2f} km")

cuckoo_delivery_routing()