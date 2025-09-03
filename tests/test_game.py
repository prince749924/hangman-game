
import unittest
from src.hangman.game import HangmanGame

class TestHangmanGame(unittest.TestCase):
    def setUp(self):
        self.game = HangmanGame("software", max_lives=3)

    def test_mask_initial(self):
        self.assertEqual(self.game.masked.count("_"), len("software"))
        self.assertFalse(self.game.is_won())
        self.assertFalse(self.game.is_lost())

    def test_correct_guess_reveals_all(self):
        ok, revealed = self.game.guess("o")
        self.assertTrue(ok)
        self.assertEqual(revealed, 1)
        self.assertIn("o", self.game.masked)

    def test_wrong_guess_deducts_life(self):
        lives_before = self.game.lives
        ok, _ = self.game.guess("z")
        self.assertFalse(ok)
        self.assertEqual(self.game.lives, lives_before - 1)

    def test_duplicate_guess_no_extra_penalty(self):
        self.game.guess("z")
        lives_after_one = self.game.lives
        self.game.guess("z")
        self.assertEqual(self.game.lives, lives_after_one)

    def test_win_detection(self):
        for ch in set("software"):
            self.game.guess(ch)
        self.assertTrue(self.game.is_won())
        self.assertFalse(self.game.is_lost())

    def test_loss_detection(self):
        g = HangmanGame("abc", max_lives=1)
        g.guess("z")
        self.assertTrue(g.is_lost())

    def test_phrase_support_preserves_spaces(self):
        g = HangmanGame("unit testing", max_lives=3)
        self.assertIn(" ", g.masked)
        g.guess("t")
        self.assertGreaterEqual(g.masked.count("t"), 1)

    def test_timeout_penalty(self):
        lives = self.game.lives
        self.game.apply_timeout_penalty()
        self.assertEqual(self.game.lives, lives - 1)

if __name__ == "__main__":
    unittest.main()
