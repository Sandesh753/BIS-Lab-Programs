import random

# Target mathematical system to model: f(x) = 2x^2 + 3x + 5
# Dataset of (x, y) observations
dataset = [(x, 2 * (x ** 2) + 3 * x + 5) for x in range(-5, 6)]

# Gene Expression Programming (GEP) primitives
# Head can contain functions or terminals; tail contains only terminals to guarantee valid syntax
FUNCTIONS = ['+', '-', '*']
TERMINALS = ['x', '1', '2', '3', '5']

def generate_chromosome(head_length=4):
    # Tail length formula in GEP: t = h * (max_arity - 1) + 1 (max_arity = 2)
    tail_length = head_length + 1
    head = [random.choice(FUNCTIONS + TERMINALS) for _ in range(head_length)]
    tail = [random.choice(TERMINALS) for _ in range(tail_length)]
    return head + tail

def decode_and_evaluate(chromosome, x_val):
    """
    Decodes the linear Karva-notation chromosome into an expression tree (level-order)
    and evaluates f(x) at x_val.
    """
    # Build tree structure level by level
    nodes = [{'val': chromosome[0], 'left': None, 'right': None}]
    idx = 1

    for node in nodes:
        if node['val'] in FUNCTIONS:
            node['left'] = {'val': chromosome[idx], 'left': None, 'right': None}
            nodes.append(node['left'])
            idx += 1

            node['right'] = {'val': chromosome[idx], 'left': None, 'right': None}
            nodes.append(node['right'])
            idx += 1

    def eval_node(node):
        val = node['val']
        if val == 'x':
            return float(x_val)
        elif val not in FUNCTIONS:
            return float(val)

        left_val = eval_node(node['left'])
        right_val = eval_node(node['right'])

        if val == '+':
            return left_val + right_val
        elif val == '-':
            return left_val - right_val
        elif val == '*':
            return left_val * right_val

    return eval_node(nodes[0])

def expression_to_string(chromosome):
    nodes = [{'val': chromosome[0], 'left': None, 'right': None}]
    idx = 1

    for node in nodes:
        if node['val'] in FUNCTIONS:
            node['left'] = {'val': chromosome[idx], 'left': None, 'right': None}
            nodes.append(node['left'])
            idx += 1

            node['right'] = {'val': chromosome[idx], 'left': None, 'right': None}
            nodes.append(node['right'])
            idx += 1

    def to_str(node):
        if node['val'] not in FUNCTIONS:
            return node['val']
        return f"({to_str(node['left'])} {node['val']} {to_str(node['right'])})"

    return to_str(nodes[0])

def calculate_mse(chromosome):
    total_error = 0.0
    for x_val, y_true in dataset:
        y_pred = decode_and_evaluate(chromosome, x_val)
        total_error += (y_true - y_pred) ** 2
    return total_error / len(dataset)

def mutate(chromosome, head_length=4, mutation_rate=0.3):
    mutated = chromosome.copy()
    for i in range(len(mutated)):
        if random.random() < mutation_rate:
            if i < head_length:
                mutated[i] = random.choice(FUNCTIONS + TERMINALS)
            else:
                mutated[i] = random.choice(TERMINALS)
    return mutated

def crossover(parent1, parent2):
    point = random.randint(1, len(parent1) - 1)
    return parent1[:point] + parent2[point:]

def gep_math_modeling(pop_size=30, head_length=4, iterations=5):
    population = [generate_chromosome(head_length) for _ in range(pop_size)]

    best_chromosome = None
    best_mse = float('inf')

    for iteration in range(iterations):
        evaluated = []

        for chrom in population:
            mse = calculate_mse(chrom)
            fitness = 1.0 / (1.0 + mse)
            evaluated.append((chrom, mse, fitness))

            if mse < best_mse:
                best_mse = mse
                best_chromosome = chrom.copy()

        chroms = [item[0] for item in evaluated]
        fitness_scores = [item[2] for item in evaluated]
        iteration_best = min(evaluated, key=lambda x: x[1])

        print("Iteration:", iteration + 1)
        print("Best Formula:", expression_to_string(iteration_best[0]))
        print(f"Iteration MSE: {iteration_best[1]:.4f}")
        print(f"Global Best MSE: {best_mse:.4f}")
        print()

        # Elitism + Roulette Wheel Selection for next generation
        next_population = [best_chromosome.copy()]
        total_fitness = sum(fitness_scores)
        probs = [f / total_fitness for f in fitness_scores]

        while len(next_population) < pop_size:
            p1 = random.choices(chroms, weights=probs, k=1)[0]
            p2 = random.choices(chroms, weights=probs, k=1)[0]
            child = crossover(p1, p2)
            child = mutate(child, head_length)
            next_population.append(child)

        population = next_population

    print("========== OPTIMAL MATHEMATICAL MODEL ==========")
    print("Discovered Equation: f(x) =", expression_to_string(best_chromosome))
    print("Raw Karva Chromosome:", best_chromosome)
    print(f"Minimum Mean Squared Error (MSE): {best_mse:.4f}")

gep_math_modeling()