# JobTrack

Application de suivi de candidatures : offres, candidatures, relances et brouillons de lettres.
Front React + TypeScript, API Django REST Framework, base PostgreSQL.

> Le plan complet (décisions, modèle de données, workflow) est dans [`docs/PLAN.md`](docs/PLAN.md).

## Stack

| Couche   | Outils                                                        |
| -------- | ------------------------------------------------------------- |
| Frontend | Vite, React, TypeScript (strict), ESLint, Prettier, Vitest    |
| Backend  | Python 3.12, Django 5.2, Django REST Framework, pytest, ruff  |
| Base     | PostgreSQL 16                                                 |
| Dev      | Docker Compose (PostgreSQL, Mailpit, backend)                 |
| CI       | GitHub Actions                                                |

## Prérequis

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (démarré)
- [Node.js](https://nodejs.org/) 22.12 ou plus récent (le frontend tourne hors Docker)

Python n'est pas nécessaire sur la machine : le backend tourne dans Docker.

## Lancement en local

Les commandes sont données pour PowerShell ; elles sont identiques sous bash, sauf la copie du `.env` (`cp .env.example .env`).

### 1. Configuration

```powershell
Copy-Item .env.example .env
```

Les valeurs par défaut suffisent pour le développement. Le fichier `.env` n'est jamais commité.

### 2. Base de données, mails et backend (Docker)

```powershell
docker compose up -d --build
docker compose exec backend python manage.py migrate
```

| Service    | URL                                  |
| ---------- | ------------------------------------ |
| API Django | http://localhost:8000/api/health/    |
| Mailpit    | http://localhost:8025                |
| PostgreSQL | `localhost:5432` (identifiants du `.env`) |

Le dossier `backend/` est monté dans le conteneur : le serveur redémarre à chaque modification.
Logs : `docker compose logs -f backend`. Arrêt : `docker compose down` (les données sont conservées dans le volume `pgdata`).

### 3. Frontend

```powershell
cd frontend
npm ci
npm run dev
```

Application : http://localhost:5173

## Tests et qualité

### Backend

```powershell
docker compose exec backend pytest
docker compose exec backend ruff check .
docker compose exec backend ruff format .
```

### Frontend (depuis `frontend/`)

| Commande            | Rôle                                  |
| ------------------- | ------------------------------------- |
| `npm run lint`      | ESLint                                |
| `npm run typecheck` | Vérification des types (`tsc -b`)     |
| `npm test`          | Tests Vitest                          |
| `npm run format`    | Formatage Prettier                    |
| `npm run build`     | Build de production                   |

La CI (`.github/workflows/ci.yml`) lance toutes ces vérifications sur chaque pull request, avec un vrai PostgreSQL 16.

## Variables d'environnement

Toutes les variables sont documentées dans [`.env.example`](.env.example).
En CI, elles sont définies dans le workflow ; en production, dans les config vars de l'hébergeur.
Aucun secret n'est stocké dans le dépôt.

## Workflow Git

- `main` est protégée : tout passe par une branche `feature/*` et une pull request.
- Commits au format `type: description` (`feat`, `fix`, `chore`, `docs`, `test`, `ci`).
- Une PR n'est mergée que si la CI est verte et après relecture (voir le template de PR).

## Structure

```
jobtrack/
├── backend/            # Django + DRF (config/, tracker/, tests/)
├── frontend/           # Vite + React + TypeScript
├── mcp-server/         # Serveur MCP (à venir)
├── docs/               # Plan et conception
├── .github/            # CI et template de PR
├── docker-compose.yml  # PostgreSQL + Mailpit + backend
└── .env.example
```
