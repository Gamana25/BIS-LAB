import random

class LoadSchedulingGWO:
    def __init__(self, burst_times, num_cpus=3, pack_size=3, max_iters=5):
        self.bursts = burst_times
        self.num_cpus = num_cpus
        self.num_procs = len(burst_times)
        self.pack_size = pack_size
        self.max_iters = max_iters

    def fitness(self, schedule):
        # Total execution time (makespan) = max workload across all CPUs
        cpu_loads = [0] * self.num_cpus
        for proc_idx, cpu in enumerate(schedule):
            cpu_loads[cpu - 1] += self.bursts[proc_idx]
        return max(cpu_loads), cpu_loads

    def solve(self, initial_pack=None):
        pack = initial_pack or [
            [random.randint(1, self.num_cpus) for _ in range(self.num_procs)]
            for _ in range(self.pack_size)
        ]

        for it in range(1, self.max_iters + 1):
            # Rank wolves by makespan (lower max CPU load = better fitness)
            ranked = sorted(pack, key=lambda w: self.fitness(w)[0])
            alpha, beta, delta = ranked[0][:], ranked[1][:], ranked[2][:]

            print(f"=== Iteration {it} ===")
            for idx, w in enumerate(pack, 1):
                makespan, loads = self.fitness(w)
                print(f"  w{idx}: {w} -> CPU Loads: {loads} | Makespan: {makespan}")
            print(f"  Leaders -> Alpha: {alpha} ({self.fitness(alpha)[0]}), "
                  f"Beta: {beta} ({self.fitness(beta)[0]}), "
                  f"Delta: {delta} ({self.fitness(delta)[0]})\n")

            # Parameter 'a' decreases linearly from 2 to 0
            a = 2 * (1 - it / self.max_iters)

            # Update wolf positions guided by Alpha, Beta, and Delta
            new_pack = []
            for w in pack:
                updated_w = []
                for j in range(self.num_procs):
                    x_candidates = []
                    for leader in (alpha, beta, delta):
                        r1, r2 = random.random(), random.random()
                        A = 2 * a * r1 - a
                        C = 2 * r2
                        D = abs(C * leader[j] - w[j])
                        x_candidates.append(leader[j] - A * D)

                    # Average, round to discrete CPU ID [1..num_cpus], and clamp
                    new_cpu = round(sum(x_candidates) / 3)
                    new_cpu = max(1, min(self.num_cpus, new_cpu))
                    updated_w.append(new_cpu)
                new_pack.append(updated_w)

            pack = new_pack

        best_wolf = min(pack, key=lambda w: self.fitness(w)[0])
        best_makespan, best_loads = self.fitness(best_wolf)
        print(f"Final Optimal Schedule: {best_wolf} | CPU Loads: {best_loads} | Makespan: {best_makespan}")
        return best_wolf

if __name__ == "__main__":
    # Process burst times (P1..P6) and initial schedules (w1..w3) from your notes
    processes = [4, 2, 7, 3, 5, 1]
    initial_wolves = [
        [1, 2, 3, 1, 2, 3],  # w1 -> loads [7, 7, 8] -> makespan 8 (Alpha)
        [1, 1, 2, 2, 3, 3],  # w2 -> loads [6, 10, 6] -> makespan 10 (Beta)
        [1, 2, 1, 3, 2, 3],  # w3 -> loads [11, 7, 4] -> makespan 11 (Delta)
    ]

    gwo = LoadSchedulingGWO(burst_times=processes, num_cpus=3, pack_size=3, max_iters=5)
    gwo.solve(initial_pack=initial_wolves)