from ga_cli import main as cli_main
from genetic_knapsack import (
    DEFAULT_ITEMS,
    DEFAULT_PROFITS,
    DEFAULT_WEIGHTS,
    Knapsack,
)
from genetic_string_matching import (
    genetic_string_matching,
    hamming_distance,
    pairwise,
)


def test_pairwise_does_not_raise_stop_iteration():
    assert list(pairwise(["a", "b", "c", "d"])) == [("a", "b"), ("c", "d")]
    assert list(pairwise(["a", "b", "c"])) == [("a", "b")]
    assert list(Knapsack.pairwise([1, 2, 3, 4])) == [(1, 2), (3, 4)]


def test_knapsack_finds_high_profit_feasible_solution():
    solver = Knapsack(
        DEFAULT_ITEMS,
        DEFAULT_WEIGHTS,
        DEFAULT_PROFITS,
        num_genes=60,
        max_weight=250,
        num_iterations=200,
        seed=42,
    )
    sol = solver.genetic_knapsack()
    assert sol.feasible is True
    assert sol.weight <= 250
    # Known optimal for this 21-item instance with capacity 250 is > 5000
    assert sol.profit >= 5000


def test_string_matching_converges_to_exact_target():
    target = "Genetic Algo 123!"
    assert hamming_distance("abc", "axc") == 1
    gens, matched, dist = genetic_string_matching(
        target, population_size=100, max_iterations=2000, seed=42
    )
    assert dist == 0
    assert matched == target
    assert gens < 2000


def test_cli_subcommands(capsys):
    assert cli_main(["knapsack", "--generations", "50", "--seed", "1"]) == 0
    out = capsys.readouterr().out
    assert "Knapsack GA" in out

    assert cli_main(["string-match", "--target", "Hi GA!", "--seed", "1"]) == 0
    out = capsys.readouterr().out
    assert "Hi GA!" in out
