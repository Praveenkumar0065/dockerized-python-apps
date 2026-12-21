"""Prime Number Checker & Range Explorer Flask application."""

from __future__ import annotations

import math
import os
from typing import List

from flask import Flask, jsonify, render_template_string, request

MAX_CHECK_VALUE = 10**12
MAX_RANGE_SPAN = 5000

PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Prime Number Explorer</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 2rem 1rem; }
    main { max-width: 720px; margin: 0 auto; background: #1e293b; border: 1px solid #334155; border-radius: 16px; padding: 1.75rem; }
    h1 { margin-top: 0; }
    p.sub { color: #94a3b8; }
    section { margin-top: 1.5rem; padding-top: 1.25rem; border-top: 1px solid #334155; }
    form { display: flex; flex-wrap: wrap; gap: 0.6rem; margin-top: 0.75rem; }
    input { flex: 1; min-width: 120px; padding: 0.65rem 0.85rem; border-radius: 10px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; font-size: 1rem; }
    button { padding: 0.65rem 1.15rem; border-radius: 10px; border: none; background: #6366f1; color: #fff; font-weight: 600; cursor: pointer; }
    button:hover { background: #4f46e5; }
    .result { margin-top: 0.85rem; padding: 0.85rem 1rem; border-radius: 10px; background: #0f172a; border: 1px solid #334155; word-break: break-word; }
    .prime { color: #6ee7b7; }
    .not-prime { color: #fda4af; }
    .error { color: #fcd34d; }
  </style>
</head>
<body>
  <main>
    <h1>Prime Number Explorer</h1>
    <p class="sub">Containerized Flask microservice for primality testing, prime factorization, and range scanning.</p>

    <section>
      <h2>Check a Number</h2>
      <form id="checkForm">
        <input type="number" id="numberInput" placeholder="Enter an integer (e.g., 97)" required />
        <button type="submit">Check</button>
      </form>
      <div id="checkResult" class="result" hidden></div>
    </section>

    <section>
      <h2>Find Primes in Range</h2>
      <form id="rangeForm">
        <input type="number" id="startInput" placeholder="Start (e.g., 1)" required />
        <input type="number" id="endInput" placeholder="End (e.g., 100)" required />
        <button type="submit">List Primes</button>
      </form>
      <div id="rangeResult" class="result" hidden></div>
    </section>
  </main>
  <script>
    document.getElementById('checkForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const n = document.getElementById('numberInput').value;
      const box = document.getElementById('checkResult');
      box.hidden = false;
      const res = await fetch('/api/check?n=' + encodeURIComponent(n));
      const data = await res.json();
      if (!res.ok) {
        box.className = 'result error';
        box.textContent = data.error;
        return;
      }
      box.className = 'result ' + (data.is_prime ? 'prime' : 'not-prime');
      box.textContent = data.is_prime
        ? `${data.number} is a PRIME number.`
        : `${data.number} is NOT prime. Factors: ${data.factors.length ? data.factors.join(' × ') : 'none'}`;
    });

    document.getElementById('rangeForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const start = document.getElementById('startInput').value;
      const end = document.getElementById('endInput').value;
      const box = document.getElementById('rangeResult');
      box.hidden = false;
      const res = await fetch(`/api/range?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`);
      const data = await res.json();
      if (!res.ok) {
        box.className = 'result error';
        box.textContent = data.error;
        return;
      }
      box.className = 'result';
      box.textContent = `Found ${data.count} prime(s) between ${data.start} and ${data.end}: ${data.primes.join(', ') || 'None'}`;
    });
  </script>
</body>
</html>
"""


def is_prime(n: int) -> bool:
    """Deterministic trial-division primality check (6k ± 1 optimization)."""
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    i = 5
    while i <= limit:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def prime_factors(n: int) -> List[int]:
    """Return prime factorization of integer n >= 2 in ascending order."""
    if n < 2:
        return []
    factors: List[int] = []
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    d = 3
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 2
    if n > 1:
        factors.append(n)
    return factors


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template_string(PAGE_TEMPLATE)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "prime-number-app"})

    @app.get("/api/check")
    def api_check():
        raw = request.args.get("n", "").strip()
        if not raw:
            return jsonify({"error": "Query parameter 'n' is required."}), 400
        try:
            n = int(raw)
        except ValueError:
            return jsonify({"error": "Parameter 'n' must be a valid integer."}), 400
        if abs(n) > MAX_CHECK_VALUE:
            return jsonify({"error": f"Parameter 'n' must be within ±{MAX_CHECK_VALUE}."}), 400

        prime = is_prime(n)
        return jsonify({
            "number": n,
            "is_prime": prime,
            "factors": [n] if prime else prime_factors(n),
        })

    @app.get("/api/range")
    def api_range():
        raw_start = request.args.get("start", "").strip()
        raw_end = request.args.get("end", "").strip()
        if not raw_start or not raw_end:
            return jsonify({"error": "Both 'start' and 'end' query parameters are required."}), 400
        try:
            start = int(raw_start)
            end = int(raw_end)
        except ValueError:
            return jsonify({"error": "'start' and 'end' must be valid integers."}), 400
        if start > end:
            return jsonify({"error": "'start' must be less than or equal to 'end'."}), 400
        if (end - start) > MAX_RANGE_SPAN:
            return jsonify({"error": f"Range span cannot exceed {MAX_RANGE_SPAN}."}), 400
        if abs(start) > MAX_CHECK_VALUE or abs(end) > MAX_CHECK_VALUE:
            return jsonify({"error": f"Bounds must be within ±{MAX_CHECK_VALUE}."}), 400

        primes = [n for n in range(max(2, start), end + 1) if is_prime(n)]
        return jsonify({
            "start": start,
            "end": end,
            "count": len(primes),
            "primes": primes,
        })

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=False)
