import random

# Target spatial pattern on a 1D Cellular Automaton grid (e.g., alternating checkerboard / parity target)
GRID_SIZE = 12
TARGET_PATTERN = [i % 2 for i in range(GRID_SIZE)]

# Each cell evolves its binary state (0 or 1) using a local 3-cell neighborhood rule (Left, Self, Right)
# A rule table has 8 entries corresponding to neighborhoods: 000 (0) through 111 (7)
RULE_LENGTH = 8

def step_cellular_automaton(grid, rule_table):
    """Advances the 1D Cellular Automaton by one synchronous step using periodic boundaries."""
    n = len(grid)
    next_grid = [0] * n
    for i in range(n):
        left = grid[(i - 1) % n]
        center = grid[i]
        right = grid[(i + 1) % n]
        neighborhood_idx = (left << 2) | (center << 1) | right
        next_grid[i] = rule_table[neighborhood_idx]
    return next_grid

def evaluate_ca_rule(rule_table, sim_steps=6):
    """
    Simulates the Cellular Automaton from a uniform seed state and measures how closely
    the evolved grid matches the target spatial configuration (Hamming fitness).
    """
    grid = [1 if i == GRID_SIZE // 2 else 0 for i in range(GRID_SIZE)]
    for _ in range(sim_steps):
        grid = step_cellular_automaton(grid, rule_table)

    matches = sum(1 for a, b in zip(grid, TARGET_PATTERN) if a == b)
    return matches, grid

def mutate_rule(rule_table, mutation_rate=0.25):
    return [
        (1 - bit if random.random() < mutation_rate else bit)
        for bit in rule_table
    ]

def parallel_cellular_optimization(num_cells=9, iterations=5):
    """
    Parallel Cellular Algorithm (PCA):
    Candidate CA transition rules are arranged on a 2D toroidal grid (3x3).
    Every cell updates synchronously in parallel using ONLY its local Von Neumann neighbors.
    """
    rows = int(num_cells ** 0.5)
    cols = num_cells // rows

    # Initialize a 2D population grid where each cell holds a candidate 8-bit CA rule
    pop_grid = [
        [[random.randint(0, 1) for _ in range(RULE_LENGTH)] for _ in range(cols)]
        for _ in range(rows)
    ]

    best_rule = None
    best_fitness = -1
    best_grid_state = None

    for iteration in range(iterations):
        # 1. Parallel Evaluation: compute fitness of every cell's rule simultaneously
        fitness_grid = [[0] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                fitness, evolved_grid = evaluate_ca_rule(pop_grid[r][c])
                fitness_grid[r][c] = fitness

                if fitness > best_fitness:
                    best_fitness = fitness
                    best_rule = pop_grid[r][c].copy()
                    best_grid_state = evolved_grid.copy()

        # 2. Synchronous Parallel Local Update: each cell interacts only with its 4 neighbors
        next_pop_grid = [[None] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                # Von Neumann neighborhood (Self, North, South, West, East)
                neighbors = [
                    (r, c),
                    ((r - 1) % rows, c),
                    ((r + 1) % rows, c),
                    (r, (c - 1) % cols),
                    (r, (c + 1) % cols)
                ]

                # Select the highest-fitness rule in the local neighborhood
                best_nr, best_nc = max(neighbors, key=lambda pos: fitness_grid[pos[0]][pos[1]])
                local_leader_rule = pop_grid[best_nr][best_nc]

                # Recombine with current cell's rule and apply mutation
                cut = random.randint(1, RULE_LENGTH - 1)
                offspring_rule = pop_grid[r][c][:cut] + local_leader_rule[cut:]
                offspring_rule = mutate_rule(offspring_rule)

                # Keep offspring if it improves or matches current cell fitness
                offspring_fit, _ = evaluate_ca_rule(offspring_rule)
                if offspring_fit >= fitness_grid[r][c]:
                    next_pop_grid[r][c] = offspring_rule
                else:
                    next_pop_grid[r][c] = pop_grid[r][c].copy()

        pop_grid = next_pop_grid

        iter_best_fit = max(max(row) for row in fitness_grid)
        rule_number = int("".join(map(str, best_rule[::-1])), 2)

        print("Iteration:", iteration + 1)
        print(f"Best Wolfram Rule #{rule_number}: {best_rule}")
        print(f"Iteration Best Match: {iter_best_fit}/{GRID_SIZE} cells")
        print(f"Global Best Match: {best_fitness}/{GRID_SIZE} cells")
        print()

    final_rule_num = int("".join(map(str, best_rule[::-1])), 2)
    print("========== OPTIMAL CELLULAR AUTOMATON RULE ==========")
    print(f"Optimal Wolfram Rule: Rule {final_rule_num} -> {best_rule}")
    print("Target Pattern: ", TARGET_PATTERN)
    print("Evolved Pattern:", best_grid_state)
    print(f"Pattern Accuracy: {best_fitness}/{GRID_SIZE} ({(best_fitness / GRID_SIZE) * 100:.1f}%)")

parallel_cellular_optimization()