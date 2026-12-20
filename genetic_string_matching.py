"""String-matching Genetic Algorithm using Hamming distance fitness."""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator
import heapq
from itertools import chain
import random
import string

DEFAULT_ALPHABET = string.ascii_letters + string.digits + string.punctuation + " "


def hamming_distance(a: str, b: str) -> int:
    """Compute the Hamming distance between two strings."""
    return sum(c1 != c2 for c1, c2 in zip(a, b)) + abs(len(a) - len(b))


def _effective_alphabet(target_string: str) -> str:
    extra = "".join(sorted(set(target_string) - set(DEFAULT_ALPHABET)))
    return DEFAULT_ALPHABET + extra


def random_string_array(
    string_size: int,
    num_strings: int,
    alphabet: str = DEFAULT_ALPHABET,
    rng: random.Random | None = None,
) -> list[str]:
    r = rng if rng is not None else random
    return [
        "".join(r.choice(alphabet) for _ in range(string_size))
        for _ in range(num_strings)
    ]


def crossover(
    s1: str, s2: str, target_string: str, rng: random.Random | None = None
) -> tuple[str, str]:
    if len(target_string) <= 1:
        return s1, s2
    r = (rng if rng is not None else random).randint(1, len(target_string) - 1)
    return s1[:r] + s2[r:], s2[:r] + s1[r:]


def mutate(
    a_string: str,
    probability: float,
    alphabet: str = DEFAULT_ALPHABET,
    rng: random.Random | None = None,
) -> str:
    r = rng if rng is not None else random
    chars = list(a_string)
    for i in range(len(chars)):
        if r.random() < probability:
            chars[i] = r.choice(alphabet)
    return "".join(chars)


def find_differing_indexs(s1: str, s2: str) -> list[int]:
    return [i for i, (c1, c2) in enumerate(zip(s1, s2)) if c1 != c2]


def mutate_domain_specific(
    a_string: str,
    target_string: str,
    alphabet: str = DEFAULT_ALPHABET,
    rng: random.Random | None = None,
) -> str:
    r = rng if rng is not None else random
    indices = find_differing_indexs(a_string, target_string)
    chars = list(a_string)
    for idx in indices:
        chars[idx] = r.choice(alphabet)
    return "".join(chars)


def select_fitness(
    population: Iterable[str], target: str
) -> list[tuple[int, str, int]]:
    return [
        (index, candidate, hamming_distance(candidate, target))
        for index, candidate in enumerate(population)
    ]


def pairwise(iterable: Iterable[str]) -> Iterator[tuple[str, str]]:
    """Yield non-overlapping pairs (s0, s1), (s2, s3), ... safely on Python 3.7+."""
    it = iter(iterable)
    while True:
        try:
            first = next(it)
            second = next(it)
        except StopIteration:
            return
        yield first, second


def gen_children_size(
    population_list: list[str],
    target_string: str,
    population_size: int,
    alphabet: str = DEFAULT_ALPHABET,
    rng: random.Random | None = None,
) -> list[str]:
    r = rng if rng is not None else random
    children: list[str] = []
    parents = list(population_list)
    r.shuffle(parents)
    for s1, s2 in pairwise(parents):
        child1, child2 = crossover(s1, s2, target_string, rng=r)
        children.append(mutate(child1, 0.05, alphabet=alphabet, rng=r))
        children.append(mutate(child2, 0.25, alphabet=alphabet, rng=r))
    if len(children) < population_size:
        children.append(mutate(parents[-1], 0.05, alphabet=alphabet, rng=r))
    return children[:population_size]


def truncation_selection(
    selection_list: list[tuple[int, str, int]], num: int
) -> list[tuple[int, str, int]]:
    return heapq.nsmallest(num, selection_list, key=lambda x: x[2])


def genetic_string_matching(
    target_string: str,
    population_size: int = 100,
    max_iterations: int = 5000,
    seed: int | None = None,
    verbose: bool = False,
) -> tuple[int, str, int]:
    """Evolve a population of strings to match ``target_string``.

    Returns ``(generations_run, best_string, hamming_distance)``.
    """
    if population_size < 2:
        raise ValueError("population_size must be at least 2")
    rng = random.Random(seed)
    alphabet = _effective_alphabet(target_string)
    population_list = random_string_array(
        len(target_string), population_size, alphabet=alphabet, rng=rng
    )
    best: tuple[int, str, int] = (0, population_list[0], hamming_distance(population_list[0], target_string))

    for iteration in range(1, max_iterations + 1):
        children_list = gen_children_size(
            population_list, target_string, population_size, alphabet=alphabet, rng=rng
        )
        combined_list = chain(population_list, children_list)
        fit_list = select_fitness(combined_list, target_string)
        selected = truncation_selection(fit_list, population_size)
        best = selected[0]
        if verbose and (iteration == 1 or iteration % 25 == 0 or best[2] == 0):
            print(f"gen {iteration:4d} | dist={best[2]:3d} | {best[1]!r}")
        population_list = [entry[1] for entry in selected]
        if best[2] == 0:
            return iteration, best[1], 0

    return max_iterations, best[1], best[2]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evolve a target string using a Genetic Algorithm."
    )
    parser.add_argument(
        "--target",
        type=str,
        default="Hello, Genetic Algorithms!",
        help="Target string to evolve.",
    )
    parser.add_argument("--population", type=int, default=100, help="Population size.")
    parser.add_argument("--max-generations", type=int, default=3000, help="Generation limit.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument("--verbose", action="store_true", help="Print evolution progress.")
    args = parser.parse_args(argv)

    gens, result, dist = genetic_string_matching(
        args.target,
        population_size=args.population,
        max_iterations=args.max_generations,
        seed=args.seed,
        verbose=args.verbose,
    )
    print(
        f"String-Match GA | generations={gens} | distance={dist} | matched={result!r}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
