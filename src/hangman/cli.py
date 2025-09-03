
from __future__ import annotations
import sys, threading, time, queue, argparse
from .game import HangmanGame
from .words import random_word

def input_with_timeout(prompt: str, timeout: int) -> str | None:
    result_q: queue.Queue[str] = queue.Queue()
    stop_event = threading.Event()

    def reader():
        try:
            s = input(prompt)
            if not stop_event.is_set():
                result_q.put(s)
        except EOFError:
            pass

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    start = time.time()
    while True:
        try:
            return result_q.get_nowait()
        except queue.Empty:
            pass
        elapsed = int(time.time() - start)
        remaining = timeout - elapsed
        if remaining <= 0:
            stop_event.set()
            return None
        sys.stdout.write(f"\rTime left: {remaining:2d}s ")
        sys.stdout.flush()
        time.sleep(1)

def show_state(game: HangmanGame):
    print("\nWord:", " ".join(ch if ch != "_" else "_" for ch in game.masked))
    print(f"Lives: {game.lives}/{game.max_lives}")
    if game.guessed:
        print("Guessed:", ", ".join(sorted(game.guessed)))

def play(level: str = "basic", max_lives: int = 6, turn_timeout: int = 15) -> None:
    print("=== Hangman (PRT582) ===")
    print("Level:", level)
    print("You have", max_lives, "lives. Each turn has a", turn_timeout, "second timer.")
    answer = random_word(level)
    game = HangmanGame(answer, max_lives=max_lives)

    while not game.is_won() and not game.is_lost():
        show_state(game)
        s = input_with_timeout("\nGuess a letter [a-z]: ", turn_timeout)
        print("")
        if s is None or not s.strip():
            print("⏰ Time's up! You lost a life.")
            game.apply_timeout_penalty()
            continue
        guess = s.strip().lower()[:1]
        if not guess.isalpha():
            print("Please enter a letter a-z.")
            continue
        ok, revealed = game.guess(guess)
        if ok:
            print(f"✅ Correct! Revealed {revealed} letter(s).")
        else:
            print("❌ Wrong! Life deducted.")

    if game.is_won():
        show_state(game)
        print("\n🎉 You won! The answer was:", game.reveal_answer())
    else:
        print("\n💀 Game over. The answer was:", game.reveal_answer())

def main():
    parser = argparse.ArgumentParser(description="Hangman (PRT582)")
    parser.add_argument("--level", choices=["basic", "intermediate"], default="basic")
    parser.add_argument("--lives", type=int, default=6)
    parser.add_argument("--timeout", type=int, default=15)
    args = parser.parse_args()
    play(level=args.level, max_lives=args.lives, turn_timeout=args.timeout)

if __name__ == "__main__":
    main()
