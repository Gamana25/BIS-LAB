import random

class NQueensGA:
    def __init__(self, n=4, pop_size=4, mut_rate=0.25, max_gens=100):
        self.n = n
        self.pop_size = pop_size
        self.mut_rate = mut_rate
        self.max_gens = max_gens
        self.max_fit = (n * (n - 1)) // 2

    def fitness(self, chrom):
        # Count diagonal conflicts (row/col conflicts prevented by 1..N permutation)
        conflicts = sum(
            abs(chrom[i] - chrom[j]) == j - i
            for i in range(self.n) for j in range(i + 1, self.n)
        )
        return self.max_fit - conflicts

    def select(self, pop, fits):
        # Select top 2 parents based on fitness
        ranked = sorted(zip(pop, fits), key=lambda x: x[1], reverse=True)
        return ranked[0][0][:], ranked[1][0][:]

    def crossover_and_repair(self, p1, p2):
        pt = random.randint(1, self.n - 1)
        raw_child = p1[:pt] + p2[pt:]

        # Repair duplicate queen positions with missing row numbers
        missing = [g for g in range(1, self.n + 1) if g not in raw_child]
        seen, repaired = set(), []
        for g in raw_child:
            if g in seen:
                repaired.append(missing.pop(0))
            else:
                seen.add(g)
                repaired.append(g)
        return pt, raw_child, repaired

    def mutate(self, chrom, force=False):
        mutated = chrom[:]
        if force or random.random() < self.mut_rate:
            i, j = random.sample(range(self.n), 2)
            mutated[i], mutated[j] = mutated[j], mutated[i]
            return mutated, (i + 1, j + 1)
        return mutated, None

    def solve(self):
        # Initial population using 1-based indexing [1..N] as in your notes
        pop = [random.sample(range(1, self.n + 1), self.n) for _ in range(self.pop_size)]
        print(f"Max Number of Non-attacking pairs = {self.n}({self.n}-1)/2 = {self.max_fit}\n")

        for gen in range(self.max_gens):
            fits = [self.fitness(ind) for ind in pop]
            print(f"--- Generation - {gen} ---")
            for ind, f in zip(pop, fits):
                print(f"  {ind}  -> Fitness: {f}")

            best_fit = max(fits)
            best_ind = pop[fits.index(best_fit)]
            if best_fit == self.max_fit:
                print(f"\nBest Solution Found: {best_ind} (Fitness = {best_fit})")
                return best_ind, best_fit, gen

            # 1. Selection
            p1, p2 = self.select(pop, fits)
            print(f"\n1. Selection -> P1 = {p1}, P2 = {p2}")

            next_pop = [best_ind[:]]  # Keep best chromosome
            while len(next_pop) < self.pop_size:
                # 2. Crossover + Repair
                pt, raw_c, rep_c = self.crossover_and_repair(p1, p2)
                print(f"2. Crossover (cut={pt}) -> Raw Child = {raw_c}")
                if raw_c != rep_c:
                    print(f"   Repairing duplicate positions -> {rep_c}")

                # 3. Mutation
                mut_c, swapped = self.mutate(rep_c)
                if swapped:
                    print(f"3. Mutation (swap col {swapped[0]} & {swapped[1]}) -> {mut_c}")
                else:
                    print(f"3. Mutation (skipped) -> {mut_c}")

                next_pop.append(mut_c)
                p1, p2 = random.sample(pop, 2)  # Pick pairs for remaining slots

            print("-" * 45)
            pop = next_pop

        return best_ind, best_fit, self.max_gens

if __name__ == "__main__":
    ga = NQueensGA(n=4, pop_size=4, mut_rate=0.25)
    sol, fit, gen = ga.solve()
    print("\nFinal Board:")
    for r in range(1, ga.n + 1):
        print(" ".join("Q" if sol[c] == r else "." for c in range(ga.n)))