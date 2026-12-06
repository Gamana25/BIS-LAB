import random

class ShortestPathPSO:
    def __init__(self, route_delays, w=0.7, c1=1.5, c2=1.5, max_iters=5):
        self.delays = route_delays              # {route_id: delay_ms}
        self.num_routes = len(route_delays)
        self.w = w                              # Inertia weight
        self.c1 = c1                            # Cognitive coefficient
        self.c2 = c2                            # Social coefficient
        self.max_iters = max_iters

    def fitness(self, route_id):
        return self.delays[route_id]

    def clamp_route(self, pos):
        return max(1, min(self.num_routes, round(pos)))

    def solve(self, initial_positions):
        n_particles = len(initial_positions)
        positions = initial_positions[:]
        velocities = [0.0] * n_particles

        # Initialize personal bests (Pbest) and global best (Gbest)
        pbest = positions[:]
        gbest = min(pbest, key=self.fitness)

        print(f"=== Iteration 0 (Initial) ===")
        print(f"  Positions: {positions} | Delays: {[self.fitness(x) for x in positions]}")
        print(f"  Pbest: {pbest} | Gbest: Route {gbest} ({self.fitness(gbest)} ms)\n")

        for t in range(1, self.max_iters + 1):
            for i in range(n_particles):
                r1, r2 = random.random(), random.random()

                # 1. Update velocity: V(t+1) = w*V(t) + c1*r1*(Pbest - X(t)) + c2*r2*(Gbest - X(t))
                velocities[i] = (
                    self.w * velocities[i]
                    + self.c1 * r1 * (pbest[i] - positions[i])
                    + self.c2 * r2 * (gbest - positions[i])
                )

                # 2. Update position: X(t+1) = X(t) + V(t+1), clamped to valid route IDs [1..5]
                positions[i] = self.clamp_route(positions[i] + velocities[i])

                # 3. Update Pbest and Gbest (lower delay = better fitness)
                if self.fitness(positions[i]) < self.fitness(pbest[i]):
                    pbest[i] = positions[i]
                if self.fitness(pbest[i]) < self.fitness(gbest):
                    gbest = pbest[i]

            print(f"=== Iteration {t} ===")
            print(f"  Positions: {positions} | Delays: {[self.fitness(x) for x in positions]}")
            print(f"  Pbest: {pbest} | Gbest: Route {gbest} ({self.fitness(gbest)} ms)\n")

        print(f"Final Optimal Path: Route {gbest} with minimum delay = {self.fitness(gbest)} ms")
        return gbest

if __name__ == "__main__":
    # Route delays (R1..R5) and initial particle positions from your notebook
    routes = {1: 20, 2: 12, 3: 8, 4: 15, 5: 25}
    init_particles = [1, 2, 4, 5, 1]  # x1=1, x2=2, x3=4, x4=5, x5=1

    pso = ShortestPathPSO(route_delays=routes, w=0.7, c1=1.5, c2=1.5, max_iters=5)
    pso.solve(initial_positions=init_particles)