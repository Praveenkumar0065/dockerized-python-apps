# Dockerized Python Applications

Two production-structured, containerized **Python + Flask** web applications with `gunicorn`, dedicated non-root `Dockerfile`s, health checks, user-defined Docker bridge networking, and Ubuntu deployment documentation.

## Applications
1. **Prime Number Explorer (`prime_app/`, port `5001`)**
   - Responsive UI + REST API: `GET /health`, `GET /api/check?n=<int>`, `GET /api/range?start=<int>&end=<int>`
   - Optimized `6k ± 1` primality test and prime factorization with strict input validation and range limits.
2. **Number Guessing Game (`guessing_app/`, port `5002`)**
   - Responsive UI + REST API: `GET /health`, `GET /api/state`, `POST /api/new`, `POST /api/guess`
   - Server-signed Flask sessions, attempt counter, guess history, configurable bounds, and best-score tracking.

## Repository Structure
```text
dockerized-python-apps/
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
├── docs/
│   └── DEPLOYMENT.md
├── prime_app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
├── guessing_app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
└── tests/
    ├── test_prime_app.py
    └── test_guessing_app.py
```

## Run Locally (Python)
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
pytest -v

# Start either app:
python -m prime_app.app     # http://localhost:5001
python -m guessing_app.app  # http://localhost:5002
```

## Run with Docker Compose
```bash
cp .env.example .env
docker compose up -d --build
```
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full Ubuntu/Linux setup, networking, and port-mapping instructions.

## Known Limitations
- **Local Docker Daemon**: In the build environment where this repo was authored, the Docker CLI/daemon was not installed; therefore, Flask apps and APIs were verified via `pytest`, while container image builds (`docker compose up --build`) should be run on a host with Docker installed.
- **Session Storage**: `guessing_app` uses signed cookie sessions (`GUESSING_SECRET_KEY`). Always override the default key in production.
