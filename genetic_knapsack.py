"""0-1 Knapsack solver using a bitarray-backed Genetic Algorithm."""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import chain, compress
import random

from bitarray import bitarray

DEFAULT_ITEMS = [
    20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120,
    130, 140, 150, 160, 170, 180, 190, 200, 210, 220,
]
DEFAULT_WEIGHTS = [
    2, 12, 14, 18, 19, 21, 23, 30, 33, 35, 37,
    39, 40, 43, 48, 49, 60, 68, 70, 78, 80,
]
DEFAULT_PROFITS = [
    200, 300, 400, 500, 600, 700, 800, 950, 980, 100, 300,
    300, 140, 190, 160, 230, 180, 300, 200, 350, 680,
]


@dataclass(frozen=True)
class KnapsackSolution:
    gene: bitarray
    profit: int
    weight: int
    feasible: bool
    selected_items: list[int]


def random_bool_list(num_of_bools: int, rng: random.Random | None = None) -> list[bool]:
    r = rng if rng is not None else random
    return [r.choice([True, False]) for _ in range(num_of_bools)]


class Knapsack:
    """Genetic algorithm solver for the 0-1 Knapsack problem using bitarrays."""

    def __init__(
        self,
        items: Sequence[int],
        weights: Sequence[int],
        profits: Sequence[int],
        num_genes: int = 60,
        max_weight: int = 250,
        num_iterations: int = 200,
        seed: int | None = None,
    ) -> None:
        if not (len(items) == len(weights) == len(profits)):
            raise ValueError("items, weights, and profits must have the same length")
        if len(items) == 0:
            raise ValueError("items must be non-empty")
        if num_genes < 2:
            raise ValueError("num_genes must be at least 2")

        self.items = list(items)
        self.itemlen = len(items)
        self.weights = list(weights)
        self.profits = list(profits)
        self.num_genes = num_genes
        self.genes: list[bitarray] = []
        self.max_weight = max_weight
        self.num_iterations = num_iterations
        self.rng = random.Random(seed)
        self.best_solution: KnapsackSolution | None = None

    def randomize_genes(self) -> list[bitarray]:
        return [
            bitarray(random_bool_list(self.itemlen, rng=self.rng))
            for _ in range(self.num_genes)
        ]

    def compute_fitness_for_gene(self, values: Sequence[int], gene: bitarray) -> int:
        return sum(compress(values, gene))

    def crossover(self, bitarr1: bitarray, bitarr2: bitarray) -> tuple[bitarray, bitarray]:
        if self.itemlen <= 1:
            return bitarr1.copy(), bitarr2.copy()
        r = self.rng.randint(1, self.itemlen - 1)
        return bitarr1[:r] + bitarr2[r:], bitarr2[:r] + bitarr1[r:]

    @staticmethod
    def pairwise(iterable: Iterable[bitarray]) -> Iterator[tuple[bitarray, bitarray]]:
        """Yield non-overlapping pairs (s0, s1), (s2, s3), ... safely on Python 3.7+."""
        it = iter(iterable)
        while True:
            try:
                first = next(it)
                second = next(it)
            except StopIteration:
                return
            yield first, second

    def mutate(self, bitarr: bitarray, probability: float) -> bitarray:
        mutated = bitarr.copy()
        for i in range(self.itemlen):
            if self.rng.random() < probability:
                mutated[i] = not mutated[i]
        return mutated

    def gen_children(self, population_list: list[bitarray]) -> list[bitarray]:
        base_rate = min(0.25, 2.0 / max(self.itemlen, 1))
        children: list[bitarray] = []
        parents = list(population_list)
        self.rng.shuffle(parents)
        for ba1, ba2 in self.pairwise(parents):
            child1, child2 = self.crossover(ba1, ba2)
            children.append(self.mutate(child1, base_rate))
            children.append(self.mutate(child2, min(0.5, base_rate * 2.0)))
        if len(children) < self.num_genes:
            children.append(self.mutate(parents[-1], base_rate))
        return children[: self.num_genes]

    def compute_weights_values(
        self, population_list: Iterable[bitarray]
    ) -> list[tuple[bitarray, int, int, bool]]:
        evaluated: list[tuple[bitarray, int, int, bool]] = []
        for gene in population_list:
            value = self.compute_fitness_for_gene(self.profits, gene)
            weight = self.compute_fitness_for_gene(self.weights, gene)
            feasible = weight <= self.max_weight
            evaluated.append((gene, value, weight, feasible))
        # Feasible solutions first (highest profit); infeasible ordered by lowest weight
        evaluated.sort(
            key=lambda x: (x[3], x[1] if x[3] else -x[2]),
            reverse=True,
        )
        return evaluated

    @staticmethod
    def truncation_selection(
        selection_list: list[tuple[bitarray, int, int, bool]], num: int
    ) -> list[tuple[bitarray, int, int, bool]]:
        return selection_list[:num]

    def genetic_knapsack(self, verbose: bool = False) -> KnapsackSolution:
        self.genes = self.randomize_genes()
        best: tuple[bitarray, int, int, bool] | None = None

        for iteration in range(self.num_iterations):
            children_list = self.gen_children(self.genes)
            combined_list = chain(self.genes, children_list)
            fit_list = self.compute_weights_values(combined_list)
            best_half = self.truncation_selection(fit_list, self.num_genes)
            candidate_best = best_half[0]
            if best is None or candidate_best[1:] != best[1:]:
                best = candidate_best
                if verbose:
                    print(
                        f"gen {iteration:4d} | profit={best[1]:6d} | "
                        f"weight={best[2]:4d}/{self.max_weight} | feasible={best[3]}"
                    )
            self.genes = [entry[0] for entry in best_half]

        assert best is not None
        selected = [item for item, chosen in zip(self.items, best[0]) if chosen]
        self.best_solution = KnapsackSolution(
            gene=best[0].copy(),
            profit=best[1],
            weight=best[2],
            feasible=best[3],
            selected_items=selected,
        )
        return self.best_solution


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Solve the 0-1 Knapsack problem with a bitarray Genetic Algorithm."
    )
    parser.add_argument("--max-weight", type=int, default=250, help="Knapsack weight capacity.")
    parser.add_argument("--population", type=int, default=60, help="Population size.")
    parser.add_argument("--generations", type=int, default=200, help="Number of generations.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument("--verbose", action="store_true", help="Print generation improvements.")
    args = parser.parse_args(argv)

    solver = Knapsack(
        DEFAULT_ITEMS,
        DEFAULT_WEIGHTS,
        DEFAULT_PROFITS,
        num_genes=args.population,
        max_weight=args.max_weight,
        num_iterations=args.generations,
        seed=args.seed,
    )
    sol = solver.genetic_knapsack(verbose=args.verbose)
    print(
        f"Knapsack GA | generations={args.generations} | capacity={args.max_weight} | "
        f"best_profit={sol.profit} | weight={sol.weight} | feasible={sol.feasible} | "
        f"items_picked={len(sol.selected_items)}/{len(DEFAULT_ITEMS)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
