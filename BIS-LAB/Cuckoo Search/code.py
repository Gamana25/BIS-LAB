import math
import random

class VMTaskSchedulingCS:
    def __init__(self, tasks, num_vms=3, n_nests=3, pa=0.25, alpha=1.0, max_iters=5):
        self.tasks = tasks
        self.num_vms = num_vms
        self.num_tasks = len(tasks)
        self.n_nests = n_nests
        self.pa = pa          # Discovery probability (fraction of worst nests abandoned)
        self.alpha = alpha    # Step size scaling factor
        self.max_iters = max_iters

    def fitness(self, nest):
        # Maximum execution time (makespan) among all VMs
        vm_times = [0] * self.num_vms
        for task_idx, vm in enumerate(nest):
            vm_times[vm - 1] += self.tasks[task_idx]
        return max(vm_times), vm_times

    def levy_flight(self, beta=1.5):
        # Mantegna's algorithm for Lévy step generation
        num = math.gamma(1 + beta) * math.sin(math.pi * beta / 2)
        den = math.gamma((1 + beta) / 2) * beta * (2 ** ((beta - 1) / 2))
        sigma = (num / den) ** (1 / beta)
        u = random.gauss(0, sigma)
        v = random.gauss(0, 1)
        return u / (abs(v) ** (1 / beta))

    def clamp_vm(self, val):
        return max(1, min(self.num_vms, round(val)))

    def solve(self, initial_nests=None):
        nests = initial_nests or [
            [random.randint(1, self.num_vms) for _ in range(self.num_tasks)]
            for _ in range(self.n_nests)
        ]

        for it in range(1, self.max_iters + 1):
            print(f"=== Iteration {it} ===")
            for idx, nest in enumerate(nests, 1):
                fit, times = self.fitness(nest)
                print(f"  Nest {idx}: {nest} -> VM Times: {times} | Fitness: {fit}")

            # 1. Generate new solution via Lévy flight from a random nest
            i = random.randrange(self.n_nests)
            step = self.levy_flight()
            x_new = [self.clamp_vm(g + self.alpha * step) for g in nests[i]]

            # 2. Compare with a randomly chosen nest j and replace if better (lower makespan)
            j = random.randrange(self.n_nests)
            if self.fitness(x_new)[0] < self.fitness(nests[j])[0]:
                nests[j] = x_new

            # 3. Abandon worst fraction (pa) of nests via biased random walk
            nests.sort(key=lambda n: self.fitness(n)[0])
            num_abandon = max(1, int(self.pa * self.n_nests))
            for idx in range(self.n_nests - num_abandon, self.n_nests):
                r = random.random()
                n1, n2 = random.sample(nests, 2)
                nests[idx] = [
                    self.clamp_vm(nests[idx][d] + r * (n1[d] - n2[d]))
                    for d in range(self.num_tasks)
                ]

            best_nest = min(nests, key=lambda n: self.fitness(n)[0])
            print(f"  Best Nest so far: {best_nest} (Fitness: {self.fitness(best_nest)[0]})\n")

        best_nest = min(nests, key=lambda n: self.fitness(n)[0])
        best_fit, best_times = self.fitness(best_nest)
        print(f"Final Optimal Solution: {best_nest} | VM Times: {best_times} | Fitness: {best_fit}")
        return best_nest

if __name__ == "__main__":
    # Tasks (T1..T6) and initial host nests (x1..x3) from your notebook
    tasks = [5, 3, 8, 2, 6, 4]
    initial_nests = [
        [1, 2, 3, 1, 2, 3],  # Nest 1 (x1) -> max(7, 9, 12) = 12 (or 9 if T6=1)
        [1, 1, 2, 2, 3, 3],  # Nest 2 (x2) -> max(8, 10, 10) = 10
        [2, 3, 1, 3, 1, 2],  # Nest 3 (x3) -> max(14, 9, 5) = 14
    ]

    cs = VMTaskSchedulingCS(tasks=tasks, num_vms=3, n_nests=3, pa=0.25, max_iters=5)
    cs.solve(initial_nests=initial_nests)