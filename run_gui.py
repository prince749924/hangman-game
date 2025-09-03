
import os, sys, string
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

CURRENT_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(CURRENT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from hangman.game import HangmanGame
from hangman.words import random_word

APP_TITLE = "Hangman — PRT582 (GUI)"
PRIMARY_BG = "#0f172a"
SURFACE_BG = "#111827"
CARD_BG    = "#1f2937"
TEXT_MAIN  = "#e5e7eb"
TEXT_MUTE  = "#9ca3af"
ACCENT     = "#22d3ee"
DANGER     = "#ef4444"

class HangmanGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("900x640")
        self.minsize(820, 560)
        self.configure(bg=PRIMARY_BG)

        self.level = tk.StringVar(value="basic")
        self.max_lives_var = tk.IntVar(value=6)
        self.turn_timeout_var = tk.IntVar(value=15)

        self.game: Optional[HangmanGame] = None
        self.time_left = 0
        self.timer_running = False

        self._build_style()
        self._build_layout()
        self.new_game()

    def _build_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=PRIMARY_BG)
        style.configure("Card.TFrame", background=CARD_BG)
        style.configure("TLabel", background=PRIMARY_BG, foreground=TEXT_MAIN, font=("Segoe UI", 11))
        style.configure("Muted.TLabel", foreground=TEXT_MUTE)
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 18))
        style.configure("Word.TLabel", font=("Consolas", 28, "bold"))
        style.configure("Lives.TLabel", font=("Segoe UI Semibold", 12), foreground=TEXT_MUTE)
        style.configure("Accent.TButton", background=ACCENT, foreground="#000", padding=8, relief="flat")
        style.map("Accent.TButton", background=[("active", "#67e8f9")])
        style.configure("Danger.TButton", background=DANGER, foreground="#fff", padding=8, relief="flat")
        style.map("Danger.TButton", background=[("active", "#f87171")])
        style.configure("Ghost.TButton", background=CARD_BG, foreground=TEXT_MAIN, padding=6, relief="flat")
        style.map("Ghost.TButton", background=[("active", "#374151")])
        style.configure("Timer.Horizontal.TProgressbar", background=ACCENT, troughcolor=SURFACE_BG)

    def _build_layout(self):
        top = ttk.Frame(self, style="TFrame"); top.pack(fill="x", padx=16, pady=(14,8))
        ttk.Label(top, text=APP_TITLE, style="Title.TLabel").pack(side="left")
        controls = ttk.Frame(top, style="TFrame"); controls.pack(side="right")
        ttk.Label(controls, text="Level:", style="Muted.TLabel").grid(row=0, column=0, padx=(0,6), pady=2, sticky="e")
        ttk.Combobox(controls, values=["basic","intermediate"], textvariable=self.level, state="readonly", width=14)            .grid(row=0, column=1, padx=(0,10), pady=2)
        ttk.Label(controls, text="Lives:", style="Muted.TLabel").grid(row=0, column=2, padx=(0,6), pady=2, sticky="e")
        ttk.Spinbox(controls, from_=1, to=12, textvariable=self.max_lives_var, width=5)            .grid(row=0, column=3, padx=(0,10), pady=2)
        ttk.Label(controls, text="Timeout (s):", style="Muted.TLabel").grid(row=0, column=4, padx=(0,6), pady=2, sticky="e")
        ttk.Spinbox(controls, from_=5, to=60, textvariable=self.turn_timeout_var, width=5)            .grid(row=0, column=5, padx=(0,10), pady=2)
        ttk.Button(controls, text="New Game", style="Accent.TButton", command=self.new_game)            .grid(row=0, column=6, padx=(6,0), pady=2)

        main = ttk.Frame(self, style="TFrame"); main.pack(fill="both", expand=True, padx=16, pady=8)
        left = ttk.Frame(main, style="Card.TFrame"); left.pack(side="left", fill="both", expand=True, padx=(0,8))
        left.grid_columnconfigure(0, weight=1); left.grid_rowconfigure(1, weight=1)
        ttk.Label(left, text="Stage", style="Muted.TLabel").grid(row=0, column=0, sticky="w", padx=12, pady=(10,4))
        self.canvas = tk.Canvas(left, background=SURFACE_BG, highlightthickness=0, height=360)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0,12))

        right = ttk.Frame(main, style="Card.TFrame"); right.pack(side="left", fill="both", expand=True, padx=(8,0))
        right.grid_columnconfigure(0, weight=1)
        self.word_label = ttk.Label(right, text="", anchor="center", style="Word.TLabel")
        self.word_label.grid(row=0, column=0, sticky="ew", padx=16, pady=(16,4))
        sub = ttk.Frame(right, style="Card.TFrame"); sub.grid(row=1, column=0, sticky="ew", padx=16)
        sub.grid_columnconfigure(0, weight=1)
        self.lives_label = ttk.Label(sub, text="", style="Lives.TLabel"); self.lives_label.grid(row=0, column=0, sticky="w")
        self.guessed_label = ttk.Label(sub, text="Guessed: –", style="Muted.TLabel"); self.guessed_label.grid(row=0, column=1, sticky="e")
        self.timer = ttk.Progressbar(right, style="Timer.Horizontal.TProgressbar", orient="horizontal", mode="determinate")
        self.timer.grid(row=2, column=0, sticky="ew", padx=16, pady=(6,2))

        kb = ttk.Frame(right, style="Card.TFrame"); kb.grid(row=3, column=0, sticky="nsew", padx=8, pady=(8,12))
        right.grid_rowconfigure(3, weight=1)
        import string as _s
        self.letter_buttons = {}
        rows = ["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]
        r = 0
        for row in rows:
            c = 0
            for ch in row:
                b = ttk.Button(kb, text=ch, style="Ghost.TButton", command=lambda ch=ch: self.on_guess(ch.lower()))
                b.grid(row=r, column=c, padx=4, pady=4, ipadx=8, ipady=6)
                self.letter_buttons[ch.lower()] = b
                c += 1
            r += 1

        bottom = ttk.Frame(self, style="TFrame"); bottom.pack(fill="x", padx=16, pady=(0,12))
        self.status_label = ttk.Label(bottom, text="Welcome to Hangman (GUI).", style="Muted.TLabel"); self.status_label.pack(side="left")
        ttk.Button(bottom, text="Give Up", style="Danger.TButton", command=self.reveal_and_stop).pack(side="right")

        self.bind("<Key>", self._key_event)

    def new_game(self):
        try:
            ans = random_word(self.level.get())
            self.game = HangmanGame(ans, max_lives=int(self.max_lives_var.get()))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start game: {e}"); return
        for b in self.letter_buttons.values():
            b.state(["!disabled"])
        self.status_label.config(text=f"New game — Level: {self.level.get()}")
        self._update_word_label(); self._update_lives_label(); self._update_guessed_label(); self._draw_stage()
        self.time_left = int(self.turn_timeout_var.get())
        self.timer["maximum"] = self.time_left; self.timer["value"] = self.time_left
        if not self.timer_running:
            self.timer_running = True; self.after(1000, self._tick_timer)

    def _tick_timer(self):
        if not self.timer_running or self.game is None: return
        self.time_left -= 1; self.timer["value"] = max(0, self.time_left)
        if self.time_left <= 0:
            self.game.apply_timeout_penalty()
            self.status_label.config(text="⏰ Time's up! Life deducted.")
            self._update_lives_label(); self._draw_stage()
            self.time_left = int(self.turn_timeout_var.get())
            self.timer["maximum"] = self.time_left; self.timer["value"] = self.time_left
            self._check_end()
        self.after(1000, self._tick_timer)

    def on_guess(self, letter: str):
        if self.game is None: return
        if letter in self.game.guessed:
            self.status_label.config(text=f"Letter '{letter}' already guessed."); return
        ok, revealed = self.game.guess(letter)
        if ok:
            self.status_label.config(text=f"✅ Correct: revealed {revealed} × '{letter}'.")
        else:
            self.status_label.config(text=f"❌ Wrong '{letter}'. Life -1.")
        if letter in self.letter_buttons: self.letter_buttons[letter].state(["disabled"])
        self._update_word_label(); self._update_lives_label(); self._update_guessed_label(); self._draw_stage()
        self.time_left = int(self.turn_timeout_var.get())
        self.timer["maximum"] = self.time_left; self.timer["value"] = self.time_left
        self._check_end()

    def _key_event(self, event):
        ch = event.char.lower() if event.char else ""
        if ch and ch in string.ascii_lowercase: self.on_guess(ch)

    def _check_end(self):
        if self.game.is_won():
            self.timer_running = False; self._disable_all_letters()
            messagebox.showinfo("You won!", f"🎉 You revealed it!\n\nAnswer: {self.game.reveal_answer()}")
            self.status_label.config(text="Finished. Start a new game to play again.")
        elif self.game.is_lost():
            self.timer_running = False; self._disable_all_letters()
            messagebox.showwarning("Game over", f"💀 Out of lives.\n\nAnswer: {self.game.reveal_answer()}")
            self.status_label.config(text="Finished. Start a new game to play again.")

    def _disable_all_letters(self):
        for b in self.letter_buttons.values(): b.state(["disabled"])

    def reveal_and_stop(self):
        if self.game:
            self.timer_running = False; self._disable_all_letters()
            messagebox.showinfo("Answer", f"The answer was:\n\n{self.game.reveal_answer()}")
            self.status_label.config(text="Revealed. Start a new game to play again.")

    def _update_word_label(self):
        masked = self.game.masked if self.game else ""
        self.word_label.config(text=" ".join(masked))

    def _update_lives_label(self):
        if not self.game: self.lives_label.config(text=""); return
        hearts = "❤" * self.game.lives + "♡" * (self.game.max_lives - self.game.lives)
        self.lives_label.config(text=f"Lives: {self.game.lives}/{self.game.max_lives}   {hearts}")

    def _update_guessed_label(self):
        if not self.game: self.guessed_label.config(text="Guessed: –"); return
        s = ", ".join(sorted(self.game.guessed)) if self.game.guessed else "–"
        self.guessed_label.config(text=f"Guessed: {s}")

    def _draw_stage(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 640; h = self.canvas.winfo_height() or 360
        base_y = h - 20
        self.canvas.create_line(40, base_y, w-40, base_y, fill="#64748b", width=4)
        self.canvas.create_line(120, base_y, 120, 30, fill="#64748b", width=4)
        self.canvas.create_line(120, 30, w//2, 30, fill="#64748b", width=4)
        self.canvas.create_line(w//2, 30, w//2, 70, fill="#64748b", width=3)
        wrong = 0
        if self.game: wrong = max(0, self.game.max_lives - self.game.lives)
        steps = 6
        to_draw = min(steps, int(round((wrong / max(1, self.game.max_lives)) * steps))) if self.game else 0
        cx = w//2; top = 70; r = 20
        if to_draw >= 1: self.canvas.create_oval(cx - r, top, cx + r, top + 2*r, outline=DANGER, width=3)
        if to_draw >= 2: self.canvas.create_line(cx, top + 2*r, cx, top + 2*r + 60, fill=DANGER, width=3)
        if to_draw >= 3: self.canvas.create_line(cx, top + 2*r + 20, cx - 30, top + 2*r + 40, fill=DANGER, width=3)
        if to_draw >= 4: self.canvas.create_line(cx, top + 2*r + 20, cx + 30, top + 2*r + 40, fill=DANGER, width=3)
        if to_draw >= 5: self.canvas.create_line(cx, top + 2*r + 60, cx - 25, top + 2*r + 95, fill=DANGER, width=3)
        if to_draw >= 6: self.canvas.create_line(cx, top + 2*r + 60, cx + 25, top + 2*r + 95, fill=DANGER, width=3)

if __name__ == "__main__":
    HangmanGUI().mainloop()
