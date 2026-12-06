import random

class KnapsackACO:
    def __init__(self, weights, values, capacity=10, n_ants=2, alpha=1, beta=1, rho=0.5, q=50, max_iters=5):
        self.weights = weights
        self.values = values
        self.capacity = capacity
        self.n_items = len(weights)
        self.n_ants = n_ants
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.q = q
        self.max_iters = max_iters
        self.pheromones = [1.0] * self.n_items
        self.heuristics = [v / w for v, w in zip(values, weights)]

    def construct_solution(self):
        solution = [0] * self.n_items
        rem_cap = self.capacity
        available = list(range(self.n_items))

        while available:
            # Filter items that fit within remaining knapsack capacity
            feasible = [i for i in available if self.weights[i] <= rem_cap]
            if not feasible:
                break

            # Calculate selection probabilities: P_i = (tau_i^alpha * eta_i^beta) / sum(...)
            probs = [(self.pheromones[i] ** self.alpha) * (self.heuristics[i] ** self.beta) for i in feasible]
            chosen = random.choices(feasible, weights=probs, k=1)[0]

            solution[chosen] = 1
            rem_cap -= self.weights[chosen]
            available.remove(chosen)

        total_val = sum(v * x for v, x in zip(self.values, solution))
        total_wt = sum(w * x for w, x in zip(self.weights, solution))
        return solution, total_val, total_wt

    def solve(self):
        gbest_sol, gbest_val = None, 0

        for it in range(1, self.max_iters + 1):
            print(f"=== Iteration {it} ===")
            ant_results = []

            for k in range(1, self.n_ants + 1):
                sol, val, wt = self.construct_solution()
                ant_results.append((sol, val))
                print(f"  Ant {k}: {sol} -> Weight: {wt}/{self.capacity} | Profit: {val}")
                if val > gbest_val:
                    gbest_sol, gbest_val = sol[:], val

            # Pheromone evaporation & deposit: tau_i = (1 - rho) * tau_i + sum(V_k / Q)
            self.pheromones = [(1 - self.rho) * tau for tau in self.pheromones]
            for sol, val in ant_results:
                delta_tau = val / self.q
                for i, selected in enumerate(sol):
                    if selected:
                        self.pheromones[i] += delta_tau

            print(f"  Updated Pheromones: {[round(t, 2) for t in self.pheromones]}")
            print(f"  Gbest so far: {gbest_sol} (Profit: {gbest_val})\n")

        print(f"Final Optimal Solution: {gbest_sol} with Maximum Profit = {gbest_val}")
        return gbest_sol, gbest_val

if __name__ == "__main__":
    # Items 1..4 weights, profits, and capacity W=10 from your notebook
    weights = [6, 3, 4, 2]
    values = [30, 14, 16, 9]

    aco = KnapsackACO(weights, values, capacity=10, n_ants=2, alpha=1, beta=1, rho=0.5, q=50, max_iters=5)
    aco.solve()