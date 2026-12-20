"""Unified CLI entry point for Genetic-Algorithims-Python."""

from __future__ import annotations

import argparse

from genetic_knapsack import main as knapsack_main
from genetic_string_matching import main as string_match_main


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ga-demo",
        description="Genetic Algorithm demos: 0-1 Knapsack (bitarray) and String Matching.",
    )
    sub = parser.add_subparsers(dest="command")

    p_knap = sub.add_parser("knapsack", help="Run the 0-1 Knapsack GA demo.")
    p_knap.add_argument("--max-weight", type=int, default=250)
    p_knap.add_argument("--population", type=int, default=60)
    p_knap.add_argument("--generations", type=int, default=200)
    p_knap.add_argument("--seed", type=int, default=42)
    p_knap.add_argument("--verbose", action="store_true")

    p_str = sub.add_parser("string-match", help="Run the String Matching GA demo.")
    p_str.add_argument("--target", type=str, default="Hello, Genetic Algorithms!")
    p_str.add_argument("--population", type=int, default=100)
    p_str.add_argument("--max-generations", type=int, default=3000)
    p_str.add_argument("--seed", type=int, default=42)
    p_str.add_argument("--verbose", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "knapsack":
        knap_argv = [
            "--max-weight", str(args.max_weight),
            "--population", str(args.population),
            "--generations", str(args.generations),
            "--seed", str(args.seed),
        ]
        if args.verbose:
            knap_argv.append("--verbose")
        return knapsack_main(knap_argv)

    if args.command == "string-match":
        str_argv = [
            "--target", args.target,
            "--population", str(args.population),
            "--max-generations", str(args.max_generations),
            "--seed", str(args.seed),
        ]
        if args.verbose:
            str_argv.append("--verbose")
        return string_match_main(str_argv)

    # Default: run both demos quickly
    knapsack_main(["--seed", "42"])
    string_match_main(["--seed", "42"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
