# Genetic-Algorithims-Python

Two Genetic Algorithm implementations in Python:

- `genetic_knapsack.py` — solves the 0-1 Knapsack problem using `bitarray` chromosomes (actual bits instead of bloated bool/int lists) with truncation selection.
- `genetic_string_matching.py` — evolves a population of strings to match any target phrase using Hamming distance fitness.

## Quickstart

Run both demos in one command with `uvx`:

```bash
uvx --from git+https://github.com/Hellisotherpeople/Genetic-Algorithims-Python ga-demo
```

Or run individual subcommands:

```bash
uvx --from git+https://github.com/Hellisotherpeople/Genetic-Algorithims-Python ga-demo knapsack --max-weight 250 --generations 200
uvx --from git+https://github.com/Hellisotherpeople/Genetic-Algorithims-Python ga-demo string-match --target "Hello, World!"
```

Both scripts are also directly runnable:

```bash
uv run python genetic_knapsack.py --verbose
uv run python genetic_string_matching.py --target "Hello!" --verbose
```

## Development

```bash
uv run pytest
```
