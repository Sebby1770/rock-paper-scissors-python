"""Tests for tic-tac-toe, higher-or-lower, hangman, and codebreaker."""

from __future__ import annotations

import random
import unittest
from unittest.mock import patch

from rps.arcade import (
    best_move,
    board_full,
    board_winner,
    empty_board,
    format_code_log,
    guess_heat,
    hangman_hint,
    hangman_won,
    judge_guess,
    mask_word,
    memory_matches,
    missed_letters,
    new_code,
    new_memory,
    new_secret,
    other_mark,
    pick_word,
    run_code,
    run_guess,
    run_hangman,
    run_memory,
    run_scramble,
    run_tictactoe,
    placed_count,
    scramble_word,
    score_code,
    valid_code,
    winning_cell,
    wrong_guesses,
)
from rps.cli import main


class TicTacToeTests(unittest.TestCase):
    def test_perfect_play_draws(self):
        board = empty_board()
        rng = random.Random(0)
        mark = "X"
        while board_winner(board) is None and not board_full(board):
            board[best_move(board, mark, rng, "perfect")] = mark
            mark = other_mark(mark)
        self.assertIsNone(board_winner(board))
        self.assertTrue(board_full(board))

    def test_perfect_takes_or_blocks_the_only_save(self):
        board = ["X", "X", "", "O", "O", "X", "X", "O", ""]
        self.assertEqual(best_move(list(board), "X", random.Random(1), "perfect"), 2)
        self.assertEqual(best_move(list(board), "O", random.Random(1), "perfect"), 2)

    def test_random_stays_on_an_open_cell(self):
        board = ["X", "", "O", "", "", "", "", "", ""]
        move = best_move(board, "O", random.Random(3), "random")
        self.assertEqual(board[move], "")

    def test_winning_cell_prefers_the_lowest_index(self):
        self.assertEqual(winning_cell(["X", "X", "", "", "", "", "", "", ""], "X"), 2)
        self.assertIsNone(winning_cell(["X", "", "", "", "", "", "", "", ""], "X"))
        self.assertEqual(winning_cell(["O", "O", "", "", "", "", "", "", ""], "O"), 2)


class GuessTests(unittest.TestCase):
    def test_judge(self):
        self.assertEqual(judge_guess(4, 9), "low")
        self.assertEqual(judge_guess(12, 9), "high")
        self.assertEqual(judge_guess(9, 9), "correct")

    def test_secret_is_stable_for_a_seed(self):
        self.assertEqual(new_secret(random.Random(4)), new_secret(random.Random(4)))
        self.assertGreaterEqual(new_secret(random.Random(4)), 1)
        self.assertLessEqual(new_secret(random.Random(4)), 100)

    def test_heat_compares_distance(self):
        self.assertIsNone(guess_heat(None, 10, 50))
        self.assertEqual(guess_heat(10, 40, 50), "warmer")
        self.assertEqual(guess_heat(40, 10, 50), "colder")
        self.assertEqual(guess_heat(40, 60, 50), "same")

    def test_second_guess_reports_heat(self):
        secret = new_secret(random.Random(4))
        first = 100 if secret < 50 else 1
        nearer = secret - 1 if secret > 1 else secret + 1
        lines: list[str] = []
        answers = iter([str(first), str(nearer), str(secret)])
        code = run_guess(seed=4, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(line in {"Higher.", "Lower."} for line in lines))
        self.assertTrue(any(line.endswith("Warmer.") or line.endswith("Colder.") or line.endswith("Same.") for line in lines))


class HangmanTests(unittest.TestCase):
    def test_mask_and_score(self):
        guessed = {"o", "z"}
        self.assertEqual(mask_word("orbit", guessed), "o _ _ _ _")
        self.assertEqual(wrong_guesses("orbit", guessed), 1)
        self.assertFalse(hangman_won("orbit", guessed))
        self.assertTrue(hangman_won("orbit", set("orbit")))

    def test_word_is_stable_for_a_seed(self):
        self.assertEqual(pick_word(random.Random(2)), pick_word(random.Random(2)))

    def test_hint_reveals_one_hidden_letter(self):
        letter = hangman_hint("orbit", {"o"}, random.Random(0))
        self.assertIn(letter, "rbit")
        self.assertEqual(
            hangman_hint("orbit", {"o"}, random.Random(0)),
            hangman_hint("orbit", {"o"}, random.Random(0)),
        )
        self.assertIsNone(hangman_hint("orbit", set("orbit"), random.Random(0)))

    def test_missed_letters_are_sorted(self):
        self.assertEqual(missed_letters("orbit", {"o", "z", "q"}), "q z")
        self.assertEqual(missed_letters("orbit", {"o", "r"}), "")


class CodeTests(unittest.TestCase):
    def test_score(self):
        self.assertEqual(score_code("1234", "1234"), (4, 0))
        self.assertEqual(score_code("1234", "1243"), (2, 2))
        self.assertEqual(score_code("1234", "4321"), (0, 4))
        self.assertEqual(score_code("1234", "5678"), (0, 0))
        self.assertEqual(score_code("1234", "1890"), (1, 0))

    def test_code_is_four_different_digits_and_stable(self):
        code = new_code(random.Random(5))
        self.assertEqual(code, new_code(random.Random(5)))
        self.assertTrue(valid_code(code))
        self.assertFalse(valid_code("1123"))
        self.assertFalse(valid_code("123"))

    def test_log_keeps_each_try(self):
        self.assertEqual(format_code_log([("1234", 1, 2)]), ["1234  1 bulls, 2 cows"])


class ArcadeCliTests(unittest.TestCase):
    def test_guess_cli_accepts_the_seeded_secret(self):
        secret = new_secret(random.Random(4))
        with patch("builtins.input", side_effect=[str(secret)]):
            code = main(["--game", "guess", "--seed", "4", "--no-color"])
        self.assertEqual(code, 0)

    def test_guess_reports_the_number(self):
        secret = new_secret(random.Random(4))
        lines: list[str] = []
        code = run_guess(seed=4, input_fn=lambda _prompt: str(secret), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"The number was {secret}" in line for line in lines))

    def test_hangman_cli_wins(self):
        word = pick_word(random.Random(2))
        lines: list[str] = []
        answers = iter(word)
        code = run_hangman(
            seed=2,
            input_fn=lambda _prompt: next(answers),
            output_fn=lines.append,
        )
        self.assertEqual(code, 0)
        self.assertTrue(any("You win." in line for line in lines))

    def test_tictactoe_quits(self):
        lines: list[str] = []
        code = run_tictactoe(
            seed=1,
            opponent="random",
            input_fn=lambda _prompt: "q",
            output_fn=lines.append,
        )
        self.assertEqual(code, 0)
        self.assertTrue(any("Thanks for playing!" in line for line in lines))

    def test_tictactoe_names_the_finish_then_the_block(self):
        finish_lines: list[str] = []
        run_tictactoe(
            seed=1,
            opponent="perfect",
            opening=["X", "X", "", "", "", "", "", "", ""],
            input_fn=lambda _prompt: "q",
            output_fn=finish_lines.append,
        )
        self.assertTrue(any("You can finish on cell 3." in line for line in finish_lines))
        block_lines: list[str] = []
        run_tictactoe(
            seed=1,
            opponent="perfect",
            opening=["O", "O", "", "", "", "", "", "", ""],
            input_fn=lambda _prompt: "q",
            output_fn=block_lines.append,
        )
        self.assertTrue(any("Block cell 3." in line for line in block_lines))

    def test_hangman_hint_reveals_then_refuses_a_second(self):
        word = pick_word(random.Random(2))
        lines: list[str] = []
        answers = iter(["?", "?", "q"])
        code = run_hangman(
            seed=2,
            input_fn=lambda _prompt: next(answers),
            output_fn=lines.append,
        )
        self.assertEqual(code, 0)
        hints = [line for line in lines if line.startswith("Hint: ")]
        self.assertEqual(len(hints), 1)
        letter = hints[0].removeprefix("Hint: ").rstrip(".")
        self.assertIn(letter, word)
        self.assertTrue(any("Hint already used." in line for line in lines))
        self.assertTrue(any(f"The word was {word}" in line for line in lines))

    def test_code_cracks_the_seeded_secret(self):
        secret = new_code(random.Random(5))
        lines: list[str] = []
        code = run_code(seed=5, input_fn=lambda _prompt: secret, output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Cracked. The code was {secret} in 1 try." in line for line in lines))

    def test_code_rejects_a_repeat_then_quits(self):
        secret = new_code(random.Random(5))
        lines: list[str] = []
        answers = iter(["1123", "q"])
        code = run_code(seed=5, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any("Enter 4 different digits." in line for line in lines))
        self.assertTrue(any(f"The code was {secret}." in line for line in lines))

    def test_default_game_is_still_rps(self):
        from rps.cli import build_parser

        args = build_parser().parse_args([])
        self.assertEqual(args.game, "rps")
        self.assertEqual(args.opponent, "perfect")
        coded = build_parser().parse_args(["--game", "code"])
        self.assertEqual(coded.game, "code")

    def test_hangman_lists_a_miss(self):
        word = pick_word(random.Random(2))
        wrong = next(letter for letter in "abcdefghijklmnopqrstuvwxyz" if letter not in word)
        lines: list[str] = []
        answers = iter([wrong, "q"])
        code = run_hangman(seed=2, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"missed {wrong}" in line for line in lines))

    def test_code_reprints_the_log(self):
        secret = new_code(random.Random(5))
        wrong = "0123" if secret != "0123" else "4567"
        bulls, cows = score_code(secret, wrong)
        lines: list[str] = []
        answers = iter([wrong, "q"])
        code = run_code(seed=5, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertIn(format_code_log([(wrong, bulls, cows)])[0], lines)


class MemoryTests(unittest.TestCase):
    def test_sequence_is_stable_digits(self):
        first = new_memory(random.Random(6))
        self.assertEqual(first, new_memory(random.Random(6)))
        self.assertEqual(len(first), 4)
        self.assertTrue(all(digit in "1234" for digit in first))

    def test_match_ignores_extra_spaces(self):
        self.assertTrue(memory_matches(["1", "3"], "1  3"))
        self.assertFalse(memory_matches(["1", "3"], "1 3 1"))

    def test_memory_clears_the_seeded_sequence(self):
        sequence = new_memory(random.Random(6))
        answers = iter(" ".join(sequence[:length]) for length in range(1, len(sequence) + 1))
        lines: list[str] = []
        code = run_memory(seed=6, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Clear. The sequence was {' '.join(sequence)}." in line for line in lines))

    def test_memory_reports_a_miss(self):
        shown = new_memory(random.Random(6))[:1]
        lines: list[str] = []
        code = run_memory(seed=6, input_fn=lambda _prompt: "9", output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Miss. The flash was {' '.join(shown)}." in line for line in lines))


class ScrambleTests(unittest.TestCase):
    def test_scramble_is_a_stable_anagram(self):
        mixed = scramble_word("orbit", random.Random(2))
        self.assertEqual(mixed, scramble_word("orbit", random.Random(2)))
        self.assertNotEqual(mixed, "orbit")
        self.assertEqual(sorted(mixed), sorted("orbit"))

    def test_scramble_solves_the_seeded_word(self):
        word = pick_word(random.Random(2))
        lines: list[str] = []
        code = run_scramble(seed=2, input_fn=lambda _prompt: word, output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Solved. The word was {word} in 1 try." in line for line in lines))
        self.assertTrue(any(line.startswith("Letters: ") and sorted(line.removeprefix("Letters: ")) == sorted(word) for line in lines))

    def test_scramble_rejects_the_wrong_length_then_quits(self):
        word = pick_word(random.Random(2))
        lines: list[str] = []
        answers = iter(["ab", "q"])
        code = run_scramble(seed=2, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Use {len(word)} letters." in line for line in lines))
        self.assertTrue(any(f"The word was {word}." in line for line in lines))

    def test_a_miss_counts_letters_in_place(self):
        self.assertEqual(placed_count("orbit", "orbit"), 5)
        self.assertEqual(placed_count("orbit", "orzzz"), 2)
        word = pick_word(random.Random(2))
        wrong = "z" * len(word)
        lines: list[str] = []
        answers = iter([wrong, "q"])
        code = run_scramble(seed=2, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        self.assertTrue(any(f"Not that word. {placed_count(word, wrong)} in place." in line for line in lines))

    def test_memory_replays_the_flash_once(self):
        sequence = new_memory(random.Random(6))
        answers = iter(["?", "?", " ".join(sequence[:1]), "q"])
        lines: list[str] = []
        code = run_memory(seed=6, input_fn=lambda _prompt: next(answers), output_fn=lines.append)
        self.assertEqual(code, 0)
        watches = [line for line in lines if line.startswith("Watch: ")]
        self.assertGreaterEqual(len(watches), 2)
        self.assertEqual(watches[0], watches[1])
        self.assertTrue(any("Replay already used." in line for line in lines))
