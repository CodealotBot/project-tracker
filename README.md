# Project Tracker — Custom Umbrel App

A lightweight, self-hosted project progress tracker. Create projects, add checklist
items, check them off, and watch a progress bar fill up. Built to run as a custom
Umbrel app (Docker Compose) with no authentication — intended for local network use.

## Features
- Create projects with a name
- Add checklist items per project
- Check items off to update a progress bar (green)
- Edit or delete individual items
- Delete entire projects
- Persistent SQLite database (stored in a Docker volume)

## Tech
- Python + Flask backend
- SQLite database
- Tailwind CSS (CDN) frontend, vanilla JS
- Gunicorn production server

## Run locally (dev)

```bash
cd project-tracker
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
# Visit http://localhost:5000
```

## Run with Docker

```bash
docker compose up -d --build
# Visit http://localhost:5000
```

## Deploy as a custom Umbrel app

1. Push this repo to GitHub (or host it somewhere reachable by your Umbrel).
2. On your Umbrel, go to **App Store → Custom Apps** (or sideload via the Umbrel UI).
3. Enter the Git repository URL for this project.
4. Umbrel builds the image from `Dockerfile` and runs `docker-compose.yml`.
5. The app is exposed at `https://umbrel.local/project-tracker` (or whatever path Umbrel assigns).

Data lives in the `project-tracker-data` Docker volume, mapped to `/data` inside the
container. It survives container restarts and app updates.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `/data/projects.db` | Path to the SQLite database file |

## License
MIT