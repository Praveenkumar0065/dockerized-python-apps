# Linux / Ubuntu & Docker Deployment Guide

## 1. Install Docker Engine on Ubuntu
```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker "$USER"
```

## 2. Build and Run Individual Containers
```bash
# Prime Number Explorer (host 5001 -> container 5001)
docker build -f prime_app/Dockerfile -t prime-number-app .
docker run -d --name prime-number-app -p 5001:5001 prime-number-app

# Number Guessing Game (host 5002 -> container 5002)
docker build -f guessing_app/Dockerfile -t number-guessing-app .
docker run -d --name number-guessing-app -p 5002:5002 \
  -e GUESSING_SECRET_KEY="$(openssl rand -hex 32)" \
  number-guessing-app
```

## 3. Container Networking with Docker Compose
```bash
cp .env.example .env
# Edit GUESSING_SECRET_KEY in .env
docker compose up -d --build
```
Both services join the user-defined bridge network `flask-apps-net`:
- Host access: `http://localhost:5001` (`prime-app`) and `http://localhost:5002` (`guessing-app`).
- Service-to-service DNS inside the network: `http://prime-app:5001/health` and `http://guessing-app:5002/health`.

## 4. Port Mapping & Verification
```bash
docker compose ps
curl http://localhost:5001/health
curl http://localhost:5002/health
docker exec -it prime-number-app curl -s http://guessing-app:5002/health || true
docker compose logs -f
```

## 5. Teardown
```bash
docker compose down
```
