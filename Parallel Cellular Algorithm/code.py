import random

class CellularAutomataTSP:
    def __init__(self, dist_matrix, cities, grid_shape=(3, 3), alpha=0.5, max_iters=5):
        self.dist = dist_matrix
        self.cities = cities
        self.n_cities = len(cities)
        self.rows, self.cols = grid_shape
        self.alpha = alpha
        self.max_iters = max_iters

    def fitness(self, tour):
        # Subtract 1 because tour uses 1..N and dist_matrix is 0..N-1
        return sum(
            self.dist[tour[i] - 1][tour[(i + 1) % self.n_cities] - 1]
            for i in range(self.n_cities)
        )

    def get_neighbors(self, idx):
        # Moore neighborhood (all surrounding cells on the 3x3 grid)
        r, c = divmod(idx, self.cols)
        neighbors = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    neighbors.append(nr * self.cols + nc)
        return neighbors

    def repair_permutation(self, raw_vec):
        # Round continuous positions to [1..N] and replace duplicates with missing cities
        rounded = [max(1, min(self.n_cities, round(v))) for v in raw_vec]
        missing = [c for c in range(1, self.n_cities + 1) if c not in rounded]
        seen, repaired = set(), []
        for c in rounded:
            if c in seen:
                repaired.append(missing.pop(0))
            else:
                seen.add(c)
                repaired.append(c)
        return repaired

    def to_names(self, tour):
        return "".join(self.cities[i - 1] for i in tour)

    def solve(self, initial_grid):
        grid = [row[:] for row in initial_grid]
        gbest = min(grid, key=self.fitness)

        print("=== Iteration 0 (Initial 3x3 Grid) ===")
        for idx, cell in enumerate(grid, 1):
            print(f"  x{idx}: {self.to_names(cell)} -> Cost: {self.fitness(cell)}")
        print(f"  Gbest: {self.to_names(gbest)} (Cost: {self.fitness(gbest)})\n")

        for t in range(1, self.max_iters + 1):
            new_grid = []
            for i in range(len(grid)):
                # (i) Examine neighbors and find local best (L_best, i)
                nbr_indices = self.get_neighbors(i)
                lbest = min((grid[n] for n in nbr_indices), key=self.fitness)

                # (ii) Update cell state: X_i(t+1) = X_i(t) + alpha * r * (L_best - X_i(t))
                r = 1.0 if t == 1 else random.random()
                raw_next = [
                    grid[i][d] + self.alpha * r * (lbest[d] - grid[i][d])
                    for d in range(self.n_cities)
                ]
                next_cell = self.repair_permutation(raw_next)

                # (iii) Keep better state or update Gbest
                chosen = next_cell if self.fitness(next_cell) <= self.fitness(grid[i]) else grid[i][:]
                new_grid.append(chosen)
                if self.fitness(chosen) < self.fitness(gbest):
                    gbest = chosen[:]

            grid = new_grid
            print(f"=== Iteration {t} ===")
            for idx, cell in enumerate(grid, 1):
                print(f"  x{idx}: {self.to_names(cell)} -> Cost: {self.fitness(cell)}")
            print(f"  Gbest: {self.to_names(gbest)} (Cost: {self.fitness(gbest)})\n")

        print(f"Final Optimal Tour: {self.to_names(gbest)} with Minimum Distance = {self.fitness(gbest)}")
        return gbest

if __name__ == "__main__":
    cities = ["A", "B", "C", "D"]
    dist_matrix = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    init_grid = [
        [1, 2, 3, 4],  # x1: ABCD (95)
        [1, 3, 2, 4],  # x2: ACBD (95)
        [1, 2, 4, 3],  # x3: ABDC (80)
        [2, 1, 3, 4],  # x4: BACD (80)
        [1, 4, 3, 2],  # x5: ADCB (95)
        [3, 1, 2, 4],  # x6: CABD (80)
        [4, 1, 2, 3],  # x7: DABC (95)
        [2, 4, 1, 3],  # x8: BDAC (95)
        [3, 2, 1, 4],  # x9: CBAD (95)
    ]

    ca_tsp = CellularAutomataTSP(dist_matrix, cities, grid_shape=(3, 3), alpha=0.5, max_iters=4)
    ca_tsp.solve(initial_grid=init_grid)