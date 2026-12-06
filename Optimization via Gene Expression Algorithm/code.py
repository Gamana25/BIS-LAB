import random

class CourseSelectionGEA:
    def __init__(self, credits, preferences, credit_limit=8, max_gens=5):
        self.credits = credits
        self.prefs = preferences
        self.limit = credit_limit
        self.n = len(credits)
        self.max_gens = max_gens

    def express_and_fitness(self, chrom):
        # Gene expression: decode binary chromosome (1 = selected, 0 = not selected)
        total_cred = sum(c * g for c, g in zip(self.credits, chrom))
        total_pref = sum(p * g for p, g in zip(self.prefs, chrom))
        excess = max(0, total_cred - self.limit)
        fitness = total_pref - 10 * excess
        return total_cred, total_pref, excess, fitness

    def solve(self, initial_pop=None):
        pop = initial_pop or [[random.randint(0, 1) for _ in range(self.n)] for _ in range(4)]

        for gen in range(self.max_gens):
            print(f"=== Generation - {gen} ===")
            evaluated = []
            for idx, ind in enumerate(pop, 1):
                cred, pref, excess, fit = self.express_and_fitness(ind)
                evaluated.append((ind, fit))
                print(f"P{idx} {ind} -> Credits: {cred}, Fitness: {pref} - 10({excess}) = {fit}")

            # 1. Selection: pick top 2 parents by fitness
            ranked = sorted(evaluated, key=lambda x: x[1], reverse=True)
            p1, p2 = ranked[0][0][:], ranked[1][0][:]
            print(f"\n1. Selection -> P1 = {p1}, P2 = {p2}")

            # 2. Crossover (single-point cut at index 3, matching your trace)
            pt = 3 if gen == 0 else random.randint(1, self.n - 1)
            child = p1[:pt] + p2[pt:]
            c_cred, c_pref, c_exc, c_fit = self.express_and_fitness(child)
            print(f"2. Crossover (cut={pt}) -> Child = {child}")
            if c_exc > 0:
                print(f"   Conflict (Exceeds limit {self.limit}) -> Fitness = {c_pref} - 10({c_exc}) = {c_fit}")
            else:
                print(f"   Valid -> Fitness = {c_fit}")

            # 3. Mutation (bit-flip genes to resolve excess credits / explore)
            mutated = child[:]
            if gen == 0:
                mutated[3], mutated[4] = 1 - mutated[3], 1 - mutated[4]  # Flip genes 4 & 5 as traced
                flipped = [4, 5]
            else:
                idx = random.randrange(self.n)
                mutated[idx] = 1 - mutated[idx]
                flipped = [idx + 1]

            _, m_pref, m_exc, m_fit = self.express_and_fitness(mutated)
            print(f"3. Mutation (flip gene {flipped}) -> {mutated} | Fitness = {m_pref} - 10({m_exc}) = {m_fit}")
            print("-" * 55)

            # Next generation keeps top parents + offspring
            pop = [p1, p2, child, mutated]

        # Final valid solution with highest fitness within credit limit
        valid = [ind for ind in pop if sum(c * g for c, g in zip(self.credits, ind)) <= self.limit]
        best = max(valid, key=lambda ind: self.express_and_fitness(ind)[3])
        _, _, _, best_fit = self.express_and_fitness(best)
        print(f"Final Best Solution -> {best} (Fitness = {best_fit})")
        return best

if __name__ == "__main__":
    # Data from your notebook tracing
    credits = [3, 4, 3, 2, 3]
    preferences = [9, 8, 6, 7, 5]
    gen0_population = [
        [1, 0, 1, 1, 0],  # P1
        [1, 1, 0, 0, 1],  # P2
        [0, 1, 1, 1, 0],  # P3
        [1, 0, 0, 1, 1],  # P4
    ]

    gea = CourseSelectionGEA(credits, preferences, credit_limit=8, max_gens=3)
    gea.solve(initial_pop=gen0_population)