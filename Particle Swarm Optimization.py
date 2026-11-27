
import random

# Objective function simulating ML model validation loss (e.g., Ridge Regression / Neural Net)
# Hyperparameters: x = learning_rate (log10 scale, e.g., -4 to 0), y = regularization_strength (0.0 to 10.0)
def ml_validation_loss(params):
    lr_log, reg = params
    # Simulated smooth loss landscape with global minimum near lr_log = -2.0 (lr = 0.01) and reg = 1.5
    loss = ((lr_log + 2.0) ** 2) * 0.4 + ((reg - 1.5) ** 2) * 0.05 + 0.12
    return loss

def pso_ml_optimization(num_particles=10, iterations=5):
    # Hyperparameter search bounds: [(lr_log_min, lr_log_max), (reg_min, reg_max)]
    bounds = [(-4.0, 0.0), (0.0, 10.0)]
    dimensions = len(bounds)

    w = 0.5    # Inertia weight
    c1 = 1.5   # Cognitive coefficient (particle's own best hyperparameter config)
    c2 = 1.5   # Social coefficient (swarm's global best hyperparameter config)

    # Initialize swarm particles (hyperparameter candidates) and velocities
    positions = []
    velocities = []
    pbest_positions = []
    pbest_losses = []

    for _ in range(num_particles):
        pos = [random.uniform(bounds[d][0], bounds[d][1]) for d in range(dimensions)]
        vel = [random.uniform(-1.0, 1.0) for _ in range(dimensions)]
        loss = ml_validation_loss(pos)

        positions.append(pos)
        velocities.append(vel)
        pbest_positions.append(pos.copy())
        pbest_losses.append(loss)

    gbest_idx = pbest_losses.index(min(pbest_losses))
    gbest_position = pbest_positions[gbest_idx].copy()
    gbest_loss = pbest_losses[gbest_idx]

    for iteration in range(iterations):
        for i in range(num_particles):
            for d in range(dimensions):
                r1 = random.random()
                r2 = random.random()

                cognitive = c1 * r1 * (pbest_positions[i][d] - positions[i][d])
                social = c2 * r2 * (gbest_position[d] - positions[i][d])
                velocities[i][d] = w * velocities[i][d] + cognitive + social

                # Update hyperparameter position and clamp within valid bounds
                positions[i][d] += velocities[i][d]
                positions[i][d] = max(bounds[d][0], min(bounds[d][1], positions[i][d]))

            current_loss = ml_validation_loss(positions[i])

            # Update personal best
            if current_loss < pbest_losses[i]:
                pbest_losses[i] = current_loss
                pbest_positions[i] = positions[i].copy()

                # Update global best
                if current_loss < gbest_loss:
                    gbest_loss = current_loss
                    gbest_position = positions[i].copy()

        iter_best_loss = min(ml_validation_loss(p) for p in positions)
        lr_actual = 10 ** gbest_position[0]

        print("Iteration:", iteration + 1)
        print(f"Best Params (lr, reg): ({lr_actual:.5f}, {gbest_position[1]:.4f})")
        print(f"Iteration Best Loss: {iter_best_loss:.4f}")
        print(f"Global Best Loss: {gbest_loss:.4f}")
        print()

    print("========== OPTIMAL ML HYPERPARAMETERS ==========")
    print(f"Optimal Learning Rate: {10 ** gbest_position[0]:.5f}")
    print(f"Optimal Regularization: {gbest_position[1]:.4f}")
    print(f"Minimum Validation Loss: {gbest_loss:.4f}")

pso_ml_optimization()