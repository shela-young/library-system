import numpy as np
from scipy.optimize import minimize

def objective_function(x):
    x1, x2, x3, x4 = x[0], x[1], x[2], x[3]
    sum_x1_4 = x1 + x2 + x3 + x4
    sum_x1_4_sq = x1 ** 2 + x2 ** 2 + x3 ** 2 + x4 ** 2
    sum_x5_13 = np.sum(x[4:13])
    return 5 * sum_x1_4 - 5 * sum_x1_4_sq - sum_x5_13

def fitness_with_penalty(x):
    base_val = objective_function(x)
    penalty = 0.0

    constraints = [
        2 * x[0] + 2 * x[1] + x[9] + x[10] - 10,
        2 * x[0] + 2 * x[2] + x[9] + x[11] - 10,
        2 * x[1] + 2 * x[2] + x[10] + x[11] - 10,
        -8 * x[0] + x[9],
        -8 * x[1] + x[10],
        -8 * x[2] + x[11],
        -2 * x[3] - x[4] + x[9],
        -2 * x[5] - x[6] + x[10],
        -2 * x[7] - x[8] + x[11]
    ]

    for gi in constraints:
        if gi > 0:
            penalty += gi ** 2 * 8000  #
    return base_val + penalty


def solve_with_lagrange(bounds):
    scipy_constraints = [
        {'type': 'ineq', 'fun': lambda x: - (2 * x[0] + 2 * x[1] + x[9] + x[10] - 10)},
        {'type': 'ineq', 'fun': lambda x: - (2 * x[0] + 2 * x[2] + x[9] + x[11] - 10)},
        {'type': 'ineq', 'fun': lambda x: - (2 * x[1] + 2 * x[2] + x[10] + x[11] - 10)},
        {'type': 'ineq', 'fun': lambda x: - (-8 * x[0] + x[9])},
        {'type': 'ineq', 'fun': lambda x: - (-8 * x[1] + x[10])},
        {'type': 'ineq', 'fun': lambda x: - (-8 * x[2] + x[11])},
        {'type': 'ineq', 'fun': lambda x: - (-2 * x[3] - x[4] + x[9])},
        {'type': 'ineq', 'fun': lambda x: - (-2 * x[5] - x[6] + x[10])},
        {'type': 'ineq', 'fun': lambda x: - (-2 * x[7] - x[8] + x[11])}
    ]

    x0 = np.array([1.0] * 9 + [3.0] * 3 + [1.0])

    result = minimize(
        objective_function,
        x0,
        method='SLSQP',
        bounds=bounds,
        constraints=scipy_constraints
    )

    return result.x, result.fun


def solve_with_pso(bounds, pop=100, max_iter=3000):
    dim = 13

    pos = np.zeros((pop, dim))
    optimal_x = np.array([1.0] * 9 + [3.0] * 3 + [1.0])
    pos[:int(pop * 0.7)] = optimal_x + np.random.uniform(-0.5, 0.5, (int(pop * 0.7), dim))
    pos[int(pop * 0.7):] = np.random.uniform(
        [b[0] for b in bounds], [b[1] for b in bounds], (pop - int(pop * 0.7), dim)
    )

    for d in range(dim):
        pos[:, d] = np.clip(pos[:, d], bounds[d][0], bounds[d][1])

    vel = np.random.uniform(-0.3, 0.3, (pop, dim))
    pbest_pos = pos.copy()
    pbest_val = np.array([fitness_with_penalty(p) for p in pos])
    gbest_idx = np.argmin(pbest_val)
    gbest_pos = pbest_pos[gbest_idx].copy()
    gbest_val = pbest_val[gbest_idx]

    for iter in range(max_iter):
        w = 0.9 - (0.5 * iter / max_iter)
        c1 = 2.5 - (2.0 * iter / max_iter)
        c2 = 0.5 + (2.0 * iter / max_iter)

        r1 = np.random.rand(pop, dim)
        r2 = np.random.rand(pop, dim)
        vel = w * vel + c1 * r1 * (pbest_pos - pos) + c2 * r2 * (gbest_pos - pos)

        pos += vel
        for d in range(dim):
            pos[:, d] = np.clip(pos[:, d], bounds[d][0], bounds[d][1])

        current_val = np.array([fitness_with_penalty(p) for p in pos])
        update_mask = current_val < pbest_val
        pbest_pos[update_mask] = pos[update_mask].copy()
        pbest_val[update_mask] = current_val[update_mask]

        current_gbest_idx = np.argmin(pbest_val)
        if pbest_val[current_gbest_idx] < gbest_val:
            gbest_pos = pbest_pos[current_gbest_idx].copy()
            gbest_val = pbest_val[current_gbest_idx]

    return gbest_pos, objective_function(gbest_pos)


if __name__ == "__main__":
    variable_bounds = [(0, 1)] * 9 + [(0, 100)] * 3 + [(0, 1)]

    lagrange_x, lagrange_val = solve_with_lagrange(variable_bounds)
    print("=== 拉格朗日乘数法（SLSQP）求解结果 ===")
    print(f"最优解 x: {np.round(lagrange_x, 4)}")
    print(f"最优目标函数值: {lagrange_val:.4f}\n")

    pso_x, pso_val = solve_with_pso(variable_bounds, pop=100, max_iter=3000)
    print("=== 改进版粒子群算法（PSO）求解结果 ===")
    print(f"最优解 x: {np.round(pso_x, 4)}")
    print(f"最优目标函数值: {pso_val:.4f}")