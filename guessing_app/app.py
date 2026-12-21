"""Number Guessing Game Flask application with session-based state."""

from __future__ import annotations

import os
import random
from typing import Tuple

from flask import Flask, jsonify, render_template_string, request, session

PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Number Guessing Game</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 2rem 1rem; }
    main { max-width: 560px; margin: 0 auto; background: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 1.75rem; }
    h1 { margin-top: 0; }
    p.sub { color: #94a3b8; }
    .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.6rem; margin: 1.25rem 0; }
    .stat { background: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 0.65rem; text-align: center; }
    .stat strong { display: block; font-size: 1.2rem; }
    .stat span { color: #94a3b8; font-size: 0.78rem; }
    form { display: flex; gap: 0.6rem; }
    input { flex: 1; padding: 0.65rem 0.85rem; border-radius: 10px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; font-size: 1rem; }
    button { padding: 0.65rem 1.1rem; border-radius: 10px; border: none; background: #10b981; color: #06281e; font-weight: 700; cursor: pointer; }
    button.secondary { background: #334155; color: #f8fafc; margin-top: 0.9rem; width: 100%; }
    .feedback { margin-top: 1rem; padding: 0.85rem 1rem; border-radius: 10px; background: #0f172a; border: 1px solid #334155; }
    .history { margin-top: 0.75rem; color: #94a3b8; font-size: 0.9rem; }
  </style>
</head>
<body>
  <main>
    <h1>Number Guessing Game</h1>
    <p class="sub" id="rangeLabel">Guess the secret number between {{ min_val }} and {{ max_val }}.</p>

    <div class="stats">
      <div class="stat"><strong id="attempts">0</strong><span>Attempts</span></div>
      <div class="stat"><strong id="best">—</strong><span>Best Score</span></div>
      <div class="stat"><strong id="status">Playing</strong><span>Status</span></div>
    </div>

    <form id="guessForm">
      <input type="number" id="guessInput" placeholder="Enter your guess" required />
      <button type="submit">Guess</button>
    </form>

    <div id="feedback" class="feedback">Start guessing to receive High / Low hints!</div>
    <div id="history" class="history"></div>
    <button type="button" id="newGameBtn" class="secondary">Start New Game</button>
  </main>
  <script>
    function renderState(data) {
      document.getElementById('rangeLabel').textContent = `Guess the secret number between ${data.min} and ${data.max}.`;
      document.getElementById('attempts').textContent = data.attempts;
      document.getElementById('best').textContent = data.best_score ?? '—';
      document.getElementById('status').textContent = data.won ? 'Won!' : 'Playing';
      document.getElementById('feedback').textContent = data.message || 'Make your next guess!';
      document.getElementById('history').textContent = data.guesses && data.guesses.length
        ? 'Previous guesses: ' + data.guesses.join(', ')
        : '';
    }

    async function loadState() {
      const res = await fetch('/api/state');
      renderState(await res.json());
    }

    document.getElementById('guessForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = document.getElementById('guessInput');
      const res = await fetch('/api/guess', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ guess: Number(input.value) }),
      });
      const data = await res.json();
      if (!res.ok) {
        document.getElementById('feedback').textContent = data.error;
        return;
      }
      renderState(data);
      input.value = '';
      input.focus();
    });

    document.getElementById('newGameBtn').addEventListener('click', async () => {
      const res = await fetch('/api/new', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
      renderState(await res.json());
    });

    loadState();
  </script>
</body>
</html>
"""


def _ensure_game(default_min: int, default_max: int) -> None:
    if "target" not in session:
        session["min"] = default_min
        session["max"] = default_max
        session["target"] = random.randint(default_min, default_max)
        session["attempts"] = 0
        session["guesses"] = []
        session["won"] = False


def _state_payload(message: str = "") -> dict:
    return {
        "min": session["min"],
        "max": session["max"],
        "attempts": session["attempts"],
        "guesses": session["guesses"],
        "won": session["won"],
        "best_score": session.get("best_score"),
        "message": message,
    }


def _parse_bounds(body: dict, default_min: int, default_max: int) -> Tuple[int, int]:
    low = body.get("min", default_min)
    high = body.get("max", default_max)
    if isinstance(low, bool) or isinstance(high, bool):
        raise ValueError("Bounds must be integers.")
    low_i, high_i = int(low), int(high)
    if low_i >= high_i:
        raise ValueError("'min' must be strictly less than 'max'.")
    if (high_i - low_i) > 100000:
        raise ValueError("Range cannot exceed 100,000.")
    return low_i, high_i


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.getenv("GUESSING_SECRET_KEY", "dev-only-change-in-production")
    default_min = int(os.getenv("GUESSING_MIN", "1"))
    default_max = int(os.getenv("GUESSING_MAX", "100"))

    @app.get("/")
    def index():
        _ensure_game(default_min, default_max)
        return render_template_string(PAGE_TEMPLATE, min_val=session["min"], max_val=session["max"])

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "number-guessing-app"})

    @app.get("/api/state")
    def api_state():
        _ensure_game(default_min, default_max)
        msg = "You already guessed it! Start a new game." if session["won"] else "Make your guess!"
        return jsonify(_state_payload(msg))

    @app.post("/api/new")
    def api_new():
        body = request.get_json(silent=True) or {}
        try:
            low, high = _parse_bounds(body, default_min, default_max)
        except (TypeError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

        session["min"] = low
        session["max"] = high
        session["target"] = random.randint(low, high)
        session["attempts"] = 0
        session["guesses"] = []
        session["won"] = False
        return jsonify(_state_payload(f"New game started! Pick a number between {low} and {high}."))

    @app.post("/api/guess")
    def api_guess():
        _ensure_game(default_min, default_max)
        if session["won"]:
            return jsonify(_state_payload("Round already won! Click 'Start New Game' to play again."))

        body = request.get_json(silent=True) or {}
        raw_guess = body.get("guess")
        if raw_guess is None or isinstance(raw_guess, bool):
            return jsonify({"error": "JSON body with integer 'guess' is required."}), 400
        try:
            guess = int(raw_guess)
        except (TypeError, ValueError):
            return jsonify({"error": "'guess' must be a valid integer."}), 400

        low, high = session["min"], session["max"]
        if guess < low or guess > high:
            return jsonify({"error": f"Guess must be between {low} and {high}."}), 400

        session["attempts"] = int(session["attempts"]) + 1
        guesses = list(session["guesses"])
        guesses.append(guess)
        session["guesses"] = guesses

        target = int(session["target"])
        if guess < target:
            msg = f"{guess} is too LOW! Try a higher number."
        elif guess > target:
            msg = f"{guess} is too HIGH! Try a lower number."
        else:
            session["won"] = True
            attempts = session["attempts"]
            best = session.get("best_score")
            if best is None or attempts < best:
                session["best_score"] = attempts
            msg = f"Correct! You guessed {target} in {attempts} attempt(s)."

        return jsonify(_state_payload(msg))

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5002"))
    app.run(host="0.0.0.0", port=port, debug=False)
