# Rock Paper Scissors

[![CI](https://github.com/sebastianforbes/rock-paper-scissors-python/actions/workflows/ci.yml/badge.svg)](https://github.com/sebastianforbes/rock-paper-scissors-python/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-2.7.0-brightgreen.svg)](./pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey.svg)](./pyproject.toml)

A polished command-line game suite with:

- Classic RPS **and** RPSLS (lizard / Spock)
- Six AI opponents (random, biased, counter, markov, pattern-break, adaptive)
- Best-of-N match mode
- AI vs AI tournament and head-to-head challenge modes
- Win-streak tracking and round history
- Lifetime stats with win rate, persisted to disk, with CSV export
- Six more games: tic-tac-toe (finish or block hint), higher-or-lower (warmer or colder), hangman (one `?` hint and a miss list), codebreaker (guess log), memory (one replay), and scramble (letters in place)
- Colored TTY output (no third-party deps)

## Quick start

```bash
python3 rock_paper_scissors.py
```

Or as a module after install:

```bash
pip install -e .
rock-paper-scissors
# or: rps
```

### Examples

```bash
# Classic game, random AI
python3 rock_paper_scissors.py

# RPSLS with a markov AI, best of 5, reproducible seed
python3 rock_paper_scissors.py --mode rpsls --ai markov --best-of 5 --seed 42

# Biased opponent, no colors
python3 rock_paper_scissors.py --ai biased --no-color

# Lifetime stats
python3 rock_paper_scissors.py --stats
python3 rock_paper_scissors.py --export-stats stats.csv
python3 rock_paper_scissors.py --reset-stats

# Round-robin AI tournament
python3 rock_paper_scissors.py --tournament --tournament-rounds 40 --seed 7

# Head-to-head challenge
python3 rock_paper_scissors.py --challenge adaptive --ai markov --tournament-rounds 50 --seed 3

# Other games
python3 rock_paper_scissors.py --game tictactoe --opponent perfect --seed 1
python3 rock_paper_scissors.py --game guess --seed 4
python3 rock_paper_scissors.py --game hangman --seed 2
python3 rock_paper_scissors.py --game code --seed 5
python3 rock_paper_scissors.py --game memory --seed 6
python3 rock_paper_scissors.py --game scramble --seed 2
```

Hangman accepts `?` once. That reveals one hidden letter and does not spend a wrong guess. Wrong letters stay listed beside the mask. Tic-tac-toe names the cell that finishes your line, or the cell that blocks the computer. Codebreaker is bulls and cows: four different digits, eight tries. Each earlier try stays on screen with its bulls and cows. Memory shows a growing flash of digits 1–4; you repeat it. Higher-or-lower says warmer, colder, or same after the first miss. Scramble asks you to rebuild one word from the hangman list, and a miss tells you how many letters are already in the right place. Memory lets you replay the current flash once with `?`.

### Input

| Input | Choice |
|------:|--------|
| `1` / `r` / `rock` | rock |
| `2` / `p` / `paper` | paper |
| `3` / `s` / `scissors` | scissors |
| `4` / `l` / `lizard` | lizard *(RPSLS)* |
| `5` / `k` / `v` / `spock` | spock *(RPSLS)* |
| `q` / `quit` / `exit` | leave the game |

## CLI options

| Flag | Description |
|------|-------------|
| `--game rps\|tictactoe\|guess\|hangman\|code\|memory\|scramble` | Which game (default: `rps`) |
| `--opponent random\|perfect` | Tic-tac-toe opponent (default: `perfect`) |
| `--mode classic\|rpsls` | RPS ruleset (default: `classic`) |
| `--ai random\|biased\|counter\|markov\|pattern-break\|adaptive` | Opponent strategy (default: `random`) |
| `--best-of N` | First to `N//2+1` wins |
| `--seed INT` | Seed RNG for reproducible AI play |
| `--no-color` | Disable ANSI colors |
| `--no-icons` | Disable hand/emoji icons |
| `--stats` | Print lifetime stats and exit |
| `--reset-stats` | Clear lifetime stats and exit |
| `--stats-file PATH` | Override stats JSON path |
| `--tournament` | Run a round-robin AI tournament and exit |
| `--tournament-rounds N` | Rounds per tournament or challenge matchup (default: 30) |
| `--challenge AI` | Run a named AI against `--ai` and exit |
| `--export-stats PATH` | Write lifetime stats to a CSV file and exit |
| `--version` | Print version |

Stats file resolution: `RPS_STATS_PATH` env → existing `./.rps_stats.json` → `~/.rps_stats.json`.

## AI strategies

| Name | Behavior |
|------|----------|
| `random` | Uniform choice among valid options |
| `biased` | Slightly prefers rock (~40%) |
| `counter` | Counters your previous move |
| `markov` | Predicts your next move from 1-step transitions, then counters |
| `pattern-break` | Counters repeats; otherwise avoids the obvious counter to your last move |
| `adaptive` | Markov by default; pattern-break when behind, counter when ahead |

## Library API

Backward compatible:

```python
from rock_paper_scissors import play_round, decide_winner, normalize_choice

result = play_round("r", computer_choice="scissors")
assert result.outcome == "win"

# RPSLS
from rock_paper_scissors import decide_winner
assert decide_winner("spock", "rock", mode="rpsls") == "win"
```

Package modules:

```python
from rps.game import Scoreboard, play_round
from rps.ai import create_ai
from rps.stats import load_stats, save_stats
```

## Tests

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest test_rock_paper_scissors -v
```

## macOS Python Launcher

Open `Rock Paper Scissors.py` with Python Launcher. The launcher keeps the
window open after the game ends so you can read the final score.

## Project layout

```
rock_paper_scissors.py   # BC entry + re-exports
Rock Paper Scissors.py   # macOS double-click launcher
rps/
  game.py                # core rules, scoreboard, RPSLS
  ai.py                  # opponent strategies
  stats.py               # lifetime stats I/O
  cli.py                 # argparse + interactive loop
tests/
pyproject.toml
.github/workflows/ci.yml
```

## Version

**2.0.0** — full suite overhaul (modes, AI, stats, packaging).
