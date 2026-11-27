import random
import math

# Simulated 8-bit grayscale image histogram (pixel intensities 0 to 255)
# Represents a bimodal image: dark background peak around intensity 55, bright foreground peak around 195
def generate_sample_histogram():
    histogram = [0] * 256
    for intensity in range(256):
        bg_cluster = 500 * math.exp(-((intensity - 55) ** 2) / (2 * 18 ** 2))
        fg_cluster = 420 * math.exp(-((intensity - 195) ** 2) / (2 * 22 ** 2))
        histogram[intensity] = int(bg_cluster + fg_cluster) + 1
    return histogram

HISTOGRAM = generate_sample_histogram()
TOTAL_PIXELS = sum(HISTOGRAM)
PROBABILITIES = [count / TOTAL_PIXELS for count in HISTOGRAM]

def otsu_between_class_variance(thresholds):
    """
    Multi-level Otsu objective function for image segmentation:
    Evaluates between-class variance for two intensity thresholds [T1, T2]
    dividing the image into Background, Midground, and Foreground regions.
    Higher variance = cleaner separation of image regions.
    """
    t1, t2 = sorted([int(round(t)) for t in thresholds])
    t1 = max(1, min(253, t1))
    t2 = max(t1 + 1, min(254, t2))

    classes = [(0, t1), (t1, t2), (t2, 256)]
    global_mean = sum(i * PROBABILITIES[i] for i in range(256))
    between_variance = 0.0

    for start, end in classes:
        weight = sum(PROBABILITIES[start:end])
        if weight > 0:
            class_mean = sum(i * PROBABILITIES[i] for i in range(start, end)) / weight
            between_variance += weight * ((class_mean - global_mean) ** 2)

    return between_variance

def gwo_image_segmentation(num_wolves=12, num_thresholds=2, iterations=5):
    # Intensity search bounds: [1, 254] for 8-bit grayscale pixel values
    lower_bound = 1.0
    upper_bound = 254.0

    # Initialize wolf pack positions (candidate threshold pairs)
    wolves = [
        sorted([random.uniform(lower_bound, upper_bound) for _ in range(num_thresholds)])
        for _ in range(num_wolves)
    ]

    # Alpha (best), Beta (second best), and Delta (third best) threshold solutions
    alpha_pos = None
    alpha_score = -float('inf')

    beta_pos = None
    beta_score = -float('inf')

    delta_pos = None
    delta_score = -float('inf')

    for iteration in range(iterations):
        # Evaluate fitness (Otsu between-class variance) and update Alpha, Beta, Delta leaders
        for i in range(num_wolves):
            fitness = otsu_between_class_variance(wolves[i])

            if fitness > alpha_score:
                delta_score, delta_pos = beta_score, beta_pos.copy() if beta_pos else None
                beta_score, beta_pos = alpha_score, alpha_pos.copy() if alpha_pos else None
                alpha_score, alpha_pos = fitness, wolves[i].copy()
            elif fitness > beta_score:
                delta_score, delta_pos = beta_score, beta_pos.copy() if beta_pos else None
                beta_score, beta_pos = fitness, wolves[i].copy()
            elif fitness > delta_score:
                delta_score, delta_pos = fitness, wolves[i].copy()

        # Parameter 'a' decreases linearly from 2 to 0 to transition from exploration to encirclement
        a = 2.0 - iteration * (2.0 / iterations)

        # Update each wolf's threshold position guided by Alpha, Beta, and Delta
        for i in range(num_wolves):
            for d in range(num_thresholds):
                r1, r2 = random.random(), random.random()
                A1 = 2 * a * r1 - a
                C1 = 2 * r2
                D_alpha = abs(C1 * alpha_pos[d] - wolves[i][d])
                X1 = alpha_pos[d] - A1 * D_alpha

                r1, r2 = random.random(), random.random()
                A2 = 2 * a * r1 - a
                C2 = 2 * r2
                D_beta = abs(C2 * beta_pos[d] - wolves[i][d])
                X2 = beta_pos[d] - A2 * D_beta

                r1, r2 = random.random(), random.random()
                A3 = 2 * a * r1 - a
                C3 = 2 * r2
                D_delta = abs(C3 * delta_pos[d] - wolves[i][d])
                X3 = delta_pos[d] - A3 * D_delta

                new_val = (X1 + X2 + X3) / 3.0
                wolves[i][d] = max(lower_bound, min(upper_bound, new_val))

            wolves[i].sort()

        best_thresholds = sorted([int(round(t)) for t in alpha_pos])
        print("Iteration:", iteration + 1)
        print("Best Thresholds (T1, T2):", best_thresholds)
        print(f"Between-Class Variance (Fitness): {alpha_score:.4f}")
        print()

    final_thresholds = sorted([int(round(t)) for t in alpha_pos])
    print("========== OPTIMAL IMAGE SEGMENTATION ==========")
    print("Optimal Pixel Thresholds:", final_thresholds)
    print(f"Segmented Regions: Background [0-{final_thresholds[0]}], "
          f"Midground [{final_thresholds[0] + 1}-{final_thresholds[1]}], "
          f"Foreground [{final_thresholds[1] + 1}-255]")
    print(f"Maximum Otsu Variance: {alpha_score:.4f}")

gwo_image_segmentation()