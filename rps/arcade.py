"""Tic-tac-toe, higher-or-lower, hangman, codebreaker, memory, and scramble. Pure logic, no I/O required."""

from __future__ import annotations

import random
from typing import Callable, Literal

Mark = Literal["X", "O"]
Opponent = Literal["random", "perfect"]

WORDS: tuple[str, ...] = (
    "orbit",
    "forge",
    "pixel",
    "cipher",
    "lantern",
    "quartz",
    "velvet",
    "nebula",
    "anvil",
    "comet",
)

LINES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def empty_board() -> list[str]:
    return [""] * 9


def board_winner(board: list[str]) -> str | None:
    """Return 'X' or 'O' when a line is complete."""

    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def board_full(board: list[str]) -> bool:
    return all(cell != "" for cell in board)


def open_cells(board: list[str]) -> list[int]:
    return [index for index, cell in enumerate(board) if cell == ""]


def other_mark(mark: str) -> str:
    return "O" if mark == "X" else "X"


def _minimax(board: list[str], mark: str, ai_mark: str) -> int:
    found = board_winner(board)
    if found == ai_mark:
        return 1
    if found is not None:
        return -1
    if board_full(board):
        return 0
    scores = []
    for index in open_cells(board):
        board[index] = mark
        scores.append(_minimax(board, other_mark(mark), ai_mark))
        board[index] = ""
    if mark == ai_mark:
        return max(scores)
    return min(scores)


def best_move(board: list[str], mark: str, rng: random.Random, opponent: Opponent = "perfect") -> int:
    """Pick a cell index. `perfect` is minimax; ties are broken by the RNG."""

    opens = open_cells(board)
    if not opens:
        raise ValueError("no legal moves")
    if opponent == "random":
        return rng.choice(opens)
    if opponent != "perfect":
        raise ValueError(f"Unknown opponent: {opponent!r}. Use 'random' or 'perfect'.")
    scored: list[tuple[int, int]] = []
    for index in opens:
        board[index] = mark
        scored.append((_minimax(board, other_mark(mark), mark), index))
        board[index] = ""
    best = max(score for score, _index in scored)
    choices = [index for score, index in scored if score == best]
    return rng.choice(choices)


def winning_cell(board: list[str], mark: str) -> int | None:
    """Lowest open cell that completes a line for `mark`, or None."""

    for index in open_cells(board):
        board[index] = mark
        won = board_winner(board) == mark
        board[index] = ""
        if won:
            return index
    return None


def format_board(board: list[str]) -> str:
    cells = [cell if cell else str(index + 1) for index, cell in enumerate(board)]
    return "\n".join(" ".join(cells[index : index + 3]) for index in (0, 3, 6))


def new_secret(rng: random.Random, low: int = 1, high: int = 100) -> int:
    if low > high:
        raise ValueError("low must be <= high")
    return rng.randint(low, high)


def judge_guess(guess: int, secret: int) -> Literal["low", "high", "correct"]:
    if guess == secret:
        return "correct"
    if guess < secret:
        return "low"
    return "high"


def guess_heat(previous: int | None, guess: int, secret: int) -> str | None:
    """How this guess compares with the previous one. None on the first try."""

    if previous is None:
        return None
    before = abs(previous - secret)
    after = abs(guess - secret)
    if after < before:
        return "warmer"
    if after > before:
        return "colder"
    return "same"


def pick_word(rng: random.Random) -> str:
    return rng.choice(WORDS)


def placed_count(secret: str, guess: str) -> int:
    """Letters that already sit in the correct position."""

    return sum(left == right for left, right in zip(secret, guess))


def scramble_word(word: str, rng: random.Random) -> str:
    """An anagram of `word`. A one-letter word is returned as itself."""

    letters = list(word)
    if len(letters) < 2:
        return word
    for _ in range(8):
        rng.shuffle(letters)
        mixed = "".join(letters)
        if mixed != word:
            return mixed
    return word[1:] + word[:1]


def mask_word(word: str, guessed: set[str]) -> str:
    return " ".join(letter if letter in guessed else "_" for letter in word)


def wrong_guesses(word: str, guessed: set[str]) -> int:
    return sum(1 for letter in guessed if letter not in word)


def hangman_won(word: str, guessed: set[str]) -> bool:
    return all(letter in guessed for letter in word)


def hangman_lost(word: str, guessed: set[str], limit: int = 6) -> bool:
    return wrong_guesses(word, guessed) >= limit


def missed_letters(word: str, guessed: set[str]) -> str:
    """Wrong letters, sorted, separated by spaces."""

    return " ".join(sorted(letter for letter in guessed if letter not in word))


def hangman_hint(word: str, guessed: set[str], rng: random.Random) -> str | None:
    """One hidden letter from the word, or None when every letter is already known."""

    unseen: list[str] = []
    for letter in word:
        if letter not in guessed and letter not in unseen:
            unseen.append(letter)
    if not unseen:
        return None
    return rng.choice(unseen)


def new_code(rng: random.Random, length: int = 4) -> str:
    """A code of `length` different digits. `length` is 1–10."""

    if length < 1 or length > 10:
        raise ValueError("length must be from 1 to 10")
    pool = list("0123456789")
    rng.shuffle(pool)
    return "".join(pool[:length])


def valid_code(text: str, length: int = 4) -> bool:
    return len(text) == length and text.isdigit() and len(set(text)) == length


def score_code(secret: str, guess: str) -> tuple[int, int]:
    """Return `(bulls, cows)`.

    A bull is a digit in the right place. A cow is a digit that appears in the
    secret in a different place. Repeated digits share the smaller count.
    """

    if len(secret) != len(guess):
        raise ValueError("secret and guess must be the same length")
    bulls = sum(left == right for left, right in zip(secret, guess))
    shared = sum(min(secret.count(digit), guess.count(digit)) for digit in set(guess))
    return bulls, shared - bulls


def format_code_log(rows: list[tuple[str, int, int]]) -> list[str]:
    """One line per earlier try, so the board stays readable."""

    return [f"{guess}  {bulls} bulls, {cows} cows" for guess, bulls, cows in rows]


def new_memory(rng: random.Random, rounds: int = 4, width: int = 4) -> list[str]:
    """A growing flash of digits from 1 to `width`."""

    if rounds < 1:
        raise ValueError("rounds must be at least 1")
    if width < 1 or width > 9:
        raise ValueError("width must be from 1 to 9")
    return [str(rng.randint(1, width)) for _ in range(rounds)]


def memory_matches(shown: list[str], answer: str) -> bool:
    parts = answer.replace(",", " ").split()
    return parts == list(shown)


def run_tictactoe(
    *,
    seed: int | None = None,
    opponent: Opponent = "perfect",
    no_color: bool = False,
    opening: list[str] | None = None,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    """Player is X. Enter 1–9. `q` leaves.

    `opening` is an optional 9-cell board. Empty strings are open cells.
    """

    del no_color
    rng = random.Random(seed)
    board = list(opening) if opening is not None else empty_board()
    if len(board) != 9:
        raise ValueError("opening must have 9 cells")
    output_fn(f"Tic-tac-toe. You are X. Opponent: {opponent}.")
    output_fn("Enter a cell 1-9, or q to stop.")
    while True:
        output_fn(format_board(board))
        found = board_winner(board)
        if found == "X":
            output_fn("You win.")
            return 0
        if found == "O":
            output_fn("Computer wins.")
            return 0
        if board_full(board):
            output_fn("Draw.")
            return 0
        finish = winning_cell(board, "X")
        if finish is not None:
            output_fn(f"You can finish on cell {finish + 1}.")
        else:
            block = winning_cell(board, "O")
            if block is not None:
                output_fn(f"Block cell {block + 1}.")
        try:
            raw = input_fn("Cell: ").strip().lower()
        except EOFError:
            output_fn("")
            return 0
        if raw in {"q", "quit", "exit"}:
            output_fn("Thanks for playing!")
            return 0
        if raw not in {str(n) for n in range(1, 10)}:
            output_fn("Enter a cell from 1 to 9.")
            continue
        index = int(raw) - 1
        if board[index]:
            output_fn("That cell is taken.")
            continue
        board[index] = "X"
        if board_winner(board) or board_full(board):
            continue
        board[best_move(board, "O", rng, opponent)] = "O"


def run_guess(
    *,
    seed: int | None = None,
    low: int = 1,
    high: int = 100,
    no_color: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    del no_color
    secret = new_secret(random.Random(seed), low, high)
    output_fn(f"Higher or lower. I am thinking of a number from {low} to {high}.")
    output_fn("After the first miss, the next try says warmer, colder, or same.")
    output_fn("Type q to stop.")
    guesses = 0
    previous: int | None = None
    while True:
        try:
            raw = input_fn("Guess: ").strip().lower()
        except EOFError:
            output_fn("")
            return 0
        if raw in {"q", "quit", "exit"}:
            output_fn(f"The number was {secret}.")
            return 0
        try:
            guess = int(raw)
        except ValueError:
            output_fn("Enter a whole number.")
            continue
        guesses += 1
        verdict = judge_guess(guess, secret)
        if verdict == "correct":
            output_fn(f"Correct. The number was {secret} in {guesses} guesses.")
            return 0
        direction = "Higher." if verdict == "low" else "Lower."
        heat = guess_heat(previous, guess, secret)
        previous = guess
        if heat is None:
            output_fn(direction)
        else:
            output_fn(f"{direction} {heat.capitalize()}.")


def run_hangman(
    *,
    seed: int | None = None,
    limit: int = 6,
    no_color: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    del no_color
    word = pick_word(random.Random(seed))
    guessed: set[str] = set()
    hints_left = 1
    output_fn(f"Hangman. {limit} wrong guesses. One letter at a time. ? uses your hint.")
    while True:
        missed = missed_letters(word, guessed)
        tail = f"   missed {missed}" if missed else ""
        output_fn(f"{mask_word(word, guessed)}   wrong {wrong_guesses(word, guessed)}/{limit}{tail}")
        if hangman_won(word, guessed):
            output_fn(f"You win. The word was {word}.")
            return 0
        if hangman_lost(word, guessed, limit):
            output_fn(f"You lose. The word was {word}.")
            return 0
        try:
            raw = input_fn("Letter: ").strip().lower()
        except EOFError:
            output_fn("")
            return 0
        if raw in {"q", "quit", "exit"}:
            output_fn(f"The word was {word}.")
            return 0
        if raw == "?":
            if hints_left <= 0:
                output_fn("Hint already used.")
                continue
            letter = hangman_hint(word, guessed, random.Random(seed))
            if letter is None:
                output_fn("No hidden letters left.")
                continue
            hints_left -= 1
            guessed.add(letter)
            output_fn(f"Hint: {letter}.")
            continue
        if len(raw) != 1 or not raw.isalpha():
            output_fn("Enter one letter.")
            continue
        if raw in guessed:
            output_fn("Already guessed.")
            continue
        guessed.add(raw)


def run_code(
    *,
    seed: int | None = None,
    length: int = 4,
    attempts: int = 8,
    no_color: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    """Bulls and cows. Guess `length` different digits. `q` reveals the code."""

    del no_color
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    code = new_code(random.Random(seed), length)
    output_fn(f"Codebreaker. {length} different digits, {attempts} tries.")
    output_fn("A bull is the right digit in the right place. A cow is the right digit in the wrong place.")
    output_fn("Earlier tries stay on screen.")
    used = 0
    log: list[tuple[str, int, int]] = []
    while used < attempts:
        for line in format_code_log(log):
            output_fn(line)
        output_fn(f"Try {used + 1}/{attempts}.")
        try:
            raw = input_fn("Code: ").strip().lower()
        except EOFError:
            output_fn("")
            return 0
        if raw in {"q", "quit", "exit"}:
            output_fn(f"The code was {code}.")
            return 0
        if not valid_code(raw, length):
            output_fn(f"Enter {length} different digits.")
            continue
        used += 1
        bulls, cows = score_code(code, raw)
        if bulls == length:
            noun = "try" if used == 1 else "tries"
            output_fn(f"Cracked. The code was {code} in {used} {noun}.")
            return 0
        output_fn(f"{bulls} bulls, {cows} cows.")
        log.append((raw, bulls, cows))
    output_fn(f"Out of tries. The code was {code}.")
    return 0


def run_memory(
    *,
    seed: int | None = None,
    rounds: int = 4,
    no_color: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    """Repeat a growing flash of digits 1–4. `q` leaves."""

    del no_color
    sequence = new_memory(random.Random(seed), rounds)
    output_fn(f"Memory. Repeat each flash. {len(sequence)} rounds. Digits 1-4.")
    output_fn("Type the digits separated by spaces. ? shows the flash once more. q stops.")
    replays = 1
    for length in range(1, len(sequence) + 1):
        shown = sequence[:length]
        output_fn("Watch: " + " ".join(shown))
        while True:
            try:
                raw = input_fn("Repeat: ").strip().lower()
            except EOFError:
                output_fn("")
                return 0
            if raw in {"q", "quit", "exit"}:
                output_fn("Thanks for playing!")
                return 0
            if raw == "?":
                if replays <= 0:
                    output_fn("Replay already used.")
                    continue
                replays -= 1
                output_fn("Watch: " + " ".join(shown))
                continue
            break
        if memory_matches(shown, raw):
            output_fn("Good.")
            continue
        output_fn(f"Miss. The flash was {' '.join(shown)}.")
        return 0
    output_fn(f"Clear. The sequence was {' '.join(sequence)}.")
    return 0


def run_scramble(
    *,
    seed: int | None = None,
    attempts: int = 6,
    no_color: bool = False,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    """Unscramble one word from the hangman list. `q` reveals it."""

    del no_color
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    rng = random.Random(seed)
    word = pick_word(rng)
    mixed = scramble_word(word, rng)
    output_fn(f"Unscramble. {len(word)} letters, {attempts} tries.")
    output_fn(f"Letters: {mixed}")
    used = 0
    while used < attempts:
        output_fn(f"Try {used + 1}/{attempts}.")
        try:
            raw = input_fn("Word: ").strip().lower().replace(" ", "")
        except EOFError:
            output_fn("")
            return 0
        if raw in {"q", "quit", "exit"}:
            output_fn(f"The word was {word}.")
            return 0
        if not raw.isalpha() or len(raw) != len(word):
            output_fn(f"Use {len(word)} letters.")
            continue
        used += 1
        if raw == word:
            noun = "try" if used == 1 else "tries"
            output_fn(f"Solved. The word was {word} in {used} {noun}.")
            return 0
        output_fn(f"Not that word. {placed_count(word, raw)} in place.")
    output_fn(f"Out of tries. The word was {word}.")
    return 0
