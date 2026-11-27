import random

# Telecommunications network topology:
# Edge weights represent link latency (in milliseconds)
network = {
    'Router_A': {'Router_B': 4, 'Router_C': 2},
    'Router_B': {'Router_A': 4, 'Router_C': 1, 'Router_D': 5, 'Router_E': 7},
    'Router_C': {'Router_A': 2, 'Router_B': 1, 'Router_D': 8, 'Router_E': 10},
    'Router_D': {'Router_B': 5, 'Router_C': 8, 'Router_E': 2, 'Router_F': 6},
    'Router_E': {'Router_B': 7, 'Router_C': 10, 'Router_D': 2, 'Router_F': 3},
    'Router_F': {'Router_D': 6, 'Router_E': 3}
}

def aco_routing(source, destination, packets=10, iterations=5):
    alpha = 1
    beta = 2
    evaporation = 0.5
    Q = 100

    pheromone = {}

    for router in network:
        for neighbor in network[router]:
            pheromone[(router, neighbor)] = 1.0

    best_route = None
    min_latency = float('inf')

    for iteration in range(iterations):
        all_routes = []

        for packet in range(packets):
            route = [source]
            current = source

            while current != destination:
                neighbors = [
                    n for n in network[current]
                    if n not in route
                ]

                if not neighbors:
                    break

                probabilities = []

                for neighbor in neighbors:
                    tau = pheromone[(current, neighbor)] ** alpha
                    eta = (1 / network[current][neighbor]) ** beta
                    probabilities.append(tau * eta)

                total = sum(probabilities)

                probabilities = [
                    p / total for p in probabilities
                ]

                next_router = random.choices(
                    neighbors, weights=probabilities
                )[0]

                route.append(next_router)
                current = next_router

            if current == destination:
                latency = 0

                for i in range(len(route) - 1):
                    latency += network[route[i]][route[i + 1]]

                all_routes.append((route, latency))

                if latency < min_latency:
                    min_latency = latency
                    best_route = route.copy()

        for link in pheromone:
            pheromone[link] *= (1 - evaporation)

        for route, latency in all_routes:
            deposit = Q / latency

            for i in range(len(route) - 1):
                link = (route[i], route[i + 1])
                pheromone[link] += deposit

                reverse_link = (route[i + 1], route[i])
                pheromone[reverse_link] += deposit

        if all_routes:
            iteration_best = min(all_routes, key=lambda x: x[1])

            print("Iteration:", iteration + 1)
            print("Best Route:", " -> ".join(iteration_best[0]))
            print("Route Latency (ms):", iteration_best[1])
            print("Global Min Latency (ms):", min_latency)
            print()

    print("========== OPTIMAL NETWORK ROUTE ==========")
    print("Optimal Route:", " -> ".join(best_route))
    print("Minimum Latency (ms):", min_latency)

aco_routing('Router_A', 'Router_F')