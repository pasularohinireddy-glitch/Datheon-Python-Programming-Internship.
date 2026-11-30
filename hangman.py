"""
╔══════════════════════════════════════════════╗
║          H A N G M A N   G A M E            ║
║   Terminal-based word guessing game          ║
║   Max 6 wrong guesses • ASCII gallows art    ║
╚══════════════════════════════════════════════╝
"""

import random
import os

# ─────────────────────────── ASCII Gallows Art ───────────────────────────────
# Stages 0 (full gallows + man) down to stage 6 (empty gallows)
# Index = number of wrong guesses made so far

HANGMAN_STAGES = [
    # Stage 0 — no mistakes
    r"""
  +---+
  |   |
      |
      |
      |
      |
=========""",

    # Stage 1 — head
    r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========""",

    # Stage 2 — head + body
    r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",

    # Stage 3 — head + body + one arm
    r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",

    # Stage 4 — head + body + two arms
    r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========""",

    # Stage 5 — head + body + arms + one leg
    r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========""",

    # Stage 6 — full man (game over)
    r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========""",
]

# ─────────────────────────── Built-in Word Bank ──────────────────────────────
# Used as fallback when words.txt is not found next to the script

BUILTIN_WORDS = [
    "python", "hangman", "keyboard", "monitor", "variable", "function",
    "library", "integer", "boolean", "exception", "algorithm", "database",
    "compiler", "terminal", "iterator", "generator", "decorator", "module",
    "package", "operator", "recursive", "polymorphism", "abstraction",
    "inheritance", "encapsulation", "framework", "interface", "prototype",
    "structure", "constant", "argument", "parameter", "namespace", "syntax",
    "runtime", "debugging", "refactor", "iteration", "attribute", "method",
    "instance", "object", "class", "thread", "process", "socket", "binary",
    "hexadecimal", "octal", "decimal", "boolean", "character", "string",
    "array", "tuple", "dictionary", "index", "slice", "append", "insert",
    "remove", "sorted", "lambda", "closure", "callback", "asynchronous",
    "concurrency", "pipeline", "parsing", "serialise", "deserialise",
    "encryption", "authentication", "authorisation", "token", "session",
]

# ─────────────────────────── Helper Functions ────────────────────────────────

def clear_screen() -> None:
    """Clear the terminal for a clean redraw."""
    os.system("cls" if os.name == "nt" else "clear")


def load_words(filepath: str = "words.txt") -> list[str]:
    """
    Load words from a .txt file (one word per line).
    Falls back to the built-in word bank if the file is not found.
    Only keeps words that are purely alphabetic and 4–12 letters long.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(script_dir, filepath)

    if os.path.isfile(full_path):
        with open(full_path, "r", encoding="utf-8") as fh:
            words = [
                w.strip().lower()
                for w in fh
                if w.strip().isalpha() and 4 <= len(w.strip()) <= 12
            ]
        if words:
            print(f"[✓] Loaded {len(words):,} words from '{filepath}'.")
            return words

    print("[!] 'words.txt' not found — using built-in word bank.")
    return BUILTIN_WORDS


def choose_word(word_list: list[str]) -> str:
    """Pick a random word from the list."""
    return random.choice(word_list).upper()


def build_display(secret: str, guessed: set[str]) -> str:
    """
    Return the masked display string, e.g. '_ A _ H _ _ N'.
    Revealed letters are shown; unguessed positions show '_'.
    """
    return "  ".join(letter if letter in guessed else "_" for letter in secret)


def print_game_state(
    stage: int,
    display: str,
    guessed_wrong: set[str],
    remaining: int,
) -> None:
    """Render the current game board to the terminal."""
    clear_screen()
    print(HANGMAN_STAGES[stage])
    print()
    print("  Word:", display)
    print()

    wrong_sorted = "  ".join(sorted(guessed_wrong)) if guessed_wrong else "None"
    print(f"  Wrong guesses : {wrong_sorted}")
    print(f"  Chances left  : {remaining}  {'❤️ ' * remaining}")
    print()
    print("  " + "─" * 42)


def print_banner() -> None:
    """Print the welcome banner."""
    clear_screen()
    print("""
╔══════════════════════════════════════════════╗
║          H A N G M A N   G A M E            ║
║                                              ║
║  Guess the hidden word one letter at a time. ║
║  You have 6 wrong guesses before it's over!  ║
╚══════════════════════════════════════════════╝
""")


def print_victory(secret: str, attempts: int) -> None:
    """Display the victory screen."""
    print("""
  ╔══════════════════════════════════════╗
  ║   🎉  YOU  WON!  Congratulations!   ║
  ╚══════════════════════════════════════╝""")
    print(f"\n  The word was : {secret}")
    print(f"  Wrong guesses: {attempts}\n")


def print_defeat(secret: str) -> None:
    """Display the defeat screen."""
    print(HANGMAN_STAGES[6])
    print("""
  ╔══════════════════════════════════════╗
  ║   💀  GAME  OVER!  You were hanged! ║
  ╚══════════════════════════════════════╝""")
    print(f"\n  The word was : {secret}\n")


def get_guess(guessed_all: set[str]) -> str:
    """
    Prompt the player for a single alphabetic letter.
    Re-prompts on invalid input or already-guessed letters.
    Returns the letter in uppercase.
    """
    while True:
        raw = input("  Enter a letter: ").strip().upper()

        if len(raw) != 1 or not raw.isalpha():
            print("  ⚠  Please enter a single letter (A–Z).")
            continue

        if raw in guessed_all:
            print(f"  ⚠  You already guessed '{raw}'. Try another letter.")
            continue

        return raw


def play_round(word_list: list[str]) -> bool:
    """
    Run one complete game round.
    Returns True if the player won, False if they lost.
    """
    MAX_WRONG = 6

    secret         = choose_word(word_list)
    guessed_right  = set()   # correctly guessed letters
    guessed_wrong  = set()   # incorrectly guessed letters
    guessed_all    = set()   # union for duplicate detection

    while True:
        wrong_count = len(guessed_wrong)
        remaining   = MAX_WRONG - wrong_count
        display     = build_display(secret, guessed_right)

        print_game_state(wrong_count, display, guessed_wrong, remaining)

        # ── Victory check ──────────────────────────────────────────────────
        if "_" not in display:
            print_victory(secret, wrong_count)
            return True

        # ── Defeat check ───────────────────────────────────────────────────
        if remaining == 0:
            print_defeat(secret)
            return False

        # ── Get player input ───────────────────────────────────────────────
        guess = get_guess(guessed_all)
        guessed_all.add(guess)

        if guess in secret:
            guessed_right.add(guess)
            if len(guessed_wrong) > 0 or any(c not in guessed_right for c in secret):
                print(f"  ✅  Nice! '{guess}' is in the word!")
        else:
            guessed_wrong.add(guess)
            print(f"  ❌  '{guess}' is not in the word. -{1} chance!")

        input("  [Press Enter to continue]")


def main() -> None:
    """Entry point: banner → load words → game loop → replay prompt."""
    print_banner()
    word_list = load_words("words.txt")
    input("\n  [Press Enter to start the game]")

    wins   = 0
    losses = 0

    while True:
        result = play_round(word_list)
        if result:
            wins += 1
        else:
            losses += 1

        print(f"  Score so far → Wins: {wins}  |  Losses: {losses}")
        print()
        replay = input("  Play again? (Y / N): ").strip().upper()
        if replay != "Y":
            clear_screen()
            print(f"""
  Thanks for playing Hangman!
  Final score → Wins: {wins}  |  Losses: {losses}
  Goodbye! 👋
""")
            break


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
