import random
from pathlib import Path


# Game settings
MAX_ATTEMPTS = 6
WORD_LIST_FILE = Path(__file__).with_name("words.txt")

FALLBACK_WORDS = [
    "apple", "bridge", "butterfly", "camera", "captain",
    "diamond", "elephant", "freedom", "galaxy", "garden",
    "harmony", "journey", "lantern", "library", "machine",
    "mountain", "mystery", "notebook", "ocean", "orange",
    "painting", "puzzle", "rainbow", "science", "sunshine",
    "teacher", "thunder", "treasure", "universe", "village"
]


# Hangman stages: starting stage + 6 incorrect guesses
HANGMAN_STAGES = [
    (
        "  +---+",
        "  |   |",
        "      |",
        "      |",
        "      |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        "      |",
        "      |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        "  |   |",
        "      |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|   |",
        "      |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        "      |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " /    |",
        "      |",
        "========="
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " / \\  |",
        "      |",
        "========="
    )
]


def load_words():
    """Load words from words.txt or use the fallback list."""

    try:
        words = [
            word.strip().lower()
            for word in WORD_LIST_FILE.read_text(
                encoding="utf-8"
            ).splitlines()
            if len(word.strip()) >= 3
            and word.strip().isascii()
            and word.strip().isalpha()
        ]

        if words:
            print(f"Successfully loaded {len(words)} words.")
            return words

    except (OSError, UnicodeError):
        pass

    print("Word file not found or empty. Using built-in words.")
    return FALLBACK_WORDS.copy()


def is_word_guessed(secret_word, guessed_letters):
    """Check whether every letter in the secret word has been guessed."""

    return all(
        letter in guessed_letters
        for letter in secret_word
    )


def display_game(secret_word, guessed_letters, wrong_guesses):
    """Display the current gallows, word, guesses, and attempts."""

    wrong_count = len(wrong_guesses)
    attempts_left = MAX_ATTEMPTS - wrong_count

    print("\n" + "-" * 40)
    print("\n".join(HANGMAN_STAGES[wrong_count]))

    masked_word = " ".join(
        letter.upper() if letter in guessed_letters else "_"
        for letter in secret_word
    )

    guessed_display = (
        ", ".join(letter.upper() for letter in sorted(guessed_letters))
        if guessed_letters
        else "None"
    )

    print(f"\nWord: {masked_word}")
    print(f"Guessed letters: {guessed_display}")
    print(f"Attempts remaining: {attempts_left}/{MAX_ATTEMPTS}")


def get_guess(guessed_letters):
    """Ask the player for a valid, previously unguessed letter."""

    while True:
        guess = input("\nGuess a letter (A-Z): ").strip().lower()

        if len(guess) != 1 or guess not in "abcdefghijklmnopqrstuvwxyz":
            print("Invalid input! Please enter one English letter (A-Z).")

        elif guess in guessed_letters:
            print(
                f"You already guessed '{guess.upper()}'. "
                "Try another letter."
            )

        else:
            return guess


def play_game(secret_word):
    """Run one complete round of Hangman."""

    guessed_letters = set()
    wrong_guesses = set()

    print("\nI have picked a word. Guess it one letter at a time!")
    print(f"You have {MAX_ATTEMPTS} incorrect guesses available.")

    while (
        len(wrong_guesses) < MAX_ATTEMPTS
        and not is_word_guessed(secret_word, guessed_letters)
    ):

        display_game(
            secret_word,
            guessed_letters,
            wrong_guesses
        )

        guess = get_guess(guessed_letters)
        guessed_letters.add(guess)

        if guess in secret_word:
            print(f"Correct! '{guess.upper()}' is in the word.")

        else:
            wrong_guesses.add(guess)

            attempts_left = MAX_ATTEMPTS - len(wrong_guesses)

            print(f"Sorry! '{guess.upper()}' is not in the word.")
            print(f"You have {attempts_left} attempt(s) left.")

    # Display the final game state
    display_game(
        secret_word,
        guessed_letters,
        wrong_guesses
    )

    # Display the final result
    if is_word_guessed(secret_word, guessed_letters):
        print("\n*** CONGRATULATIONS! YOU WIN! ***")
        print(f"You guessed the word: {secret_word.upper()}")

    else:
        print("\n*** GAME OVER! YOU LOSE! ***")
        print(f"The correct word was: {secret_word.upper()}")


def main():
    """Start the game and allow the player to play again."""

    words = load_words()

    print("\n" + "=" * 40)
    print("          WELCOME TO HANGMAN")
    print("=" * 40)

    while True:
        secret_word = random.choice(words)

        play_game(secret_word)

        play_again = input(
            "\nWould you like to play again? (y/n): "
        ).strip().lower()

        if play_again not in {"y", "yes"}:
            print("\nThanks for playing Hangman. Goodbye!")
            break


if __name__ == "__main__":
    main()
