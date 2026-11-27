import random

graph = {
    'A': {'B': 4, 'C': 2},
    'B': {'A': 4, 'C': 1, 'D': 5, 'E': 7},
    'C': {'A': 2, 'B': 1, 'D': 8, 'E': 10},
    'D': {'B': 5, 'C': 8, 'E': 2, 'F': 6},
    'E': {'B': 7, 'C': 10, 'D': 2, 'F': 3},
    'F': {'D': 6, 'E': 3}
}

def generate_random_path(start, end):
    while True:
        path = [start]
        current = start

        while current != end:
            neighbors = [n for n in graph[current] if n not in path]
            if not neighbors:
                break
            next_node = random.choice(neighbors)
            path.append(next_node)
            current = next_node

        if current == end:
            return path

def calculate_cost(path):
    cost = 0
    for i in range(len(path) - 1):
        cost += graph[path[i]][path[i + 1]]
    return cost

def roulette_wheel_selection(population, fitness_scores):
    total_fitness = sum(fitness_scores)
    probabilities = [f / total_fitness for f in fitness_scores]
    return random.choices(population, weights=probabilities, k=1)[0]

def crossover(parent1, parent2):
    common_nodes = [n for n in parent1[1:-1] if n in parent2[1:-1]]
    if not common_nodes:
        return parent1.copy()

    pivot = random.choice(common_nodes)
    idx1 = parent1.index(pivot)
    idx2 = parent2.index(pivot)

    child = parent1[:idx1] + parent2[idx2:]

    clean_child = []
    for node in child:
        if node in clean_child:
            loop_start = clean_child.index(node)
            clean_child = clean_child[:loop_start + 1]
        else:
            clean_child.append(node)

    return clean_child

def mutate(path, end, mutation_rate=0.2):
    if random.random() > mutation_rate or len(path) <= 2:
        return path

    cut_idx = random.randint(0, len(path) - 2)
    prefix = path[:cut_idx + 1]
    current = prefix[-1]

    while current != end:
        neighbors = [n for n in graph[current] if n not in prefix]
        if not neighbors:
            return path
        next_node = random.choice(neighbors)
        prefix.append(next_node)
        current = next_node

    return prefix

def ga(start, end, pop_size=10, iterations=5):
    population = [generate_random_path(start, end) for _ in range(pop_size)]

    best_path = None
    best_cost = float('inf')

    for iteration in range(iterations):
        evaluated = []

        for path in population:
            cost = calculate_cost(path)
            fitness = 1.0 / cost
            evaluated.append((path, cost, fitness))

            if cost < best_cost:
                best_cost = cost
                best_path = path.copy()

        paths = [item[0] for item in evaluated]
        fitness_scores = [item[2] for item in evaluated]

        iteration_best = min(evaluated, key=lambda x: x[1])

        print("Iteration:", iteration + 1)
        print("Best Path:", iteration_best[0])
        print("Path Cost:", iteration_best[1])
        print("Global Best Cost:", best_cost)
        print()

        next_population = []
        for _ in range(pop_size):
            parent1 = roulette_wheel_selection(paths, fitness_scores)
            parent2 = roulette_wheel_selection(paths, fitness_scores)
            child = crossover(parent1, parent2)
            child = mutate(child, end)
            next_population.append(child)

        population = next_population

    print("========== FINAL RESULT ==========")
    print("Optimal Path:", best_path)
    print("Minimum Cost:", best_cost)

ga('A', 'F')