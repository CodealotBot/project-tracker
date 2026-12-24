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
- **Update button:** check for new versions from GitHub and pull them (`/update/check`, `/update/pull`)
- Persistent SQLite database (stored in a Docker volume)

## Tech
- Python + Flask backend
- SQLite database
- Tailwind CSS (CDN) frontend, vanilla JS
- Gunicorn production server
- Git-based self-updater

## Update flow
The home page shows your current version and commit. Click **Check for update** to compare against GitHub. If a newer commit exists, a **Pull update** button appears — clicking it runs `git pull --ff-only` and refreshes the page.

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

1. Push this repo to GitHub (already done: `CodealotBot/project-tracker`).
2. On your Umbrel, go to **App Store → Custom Apps** (sideload).
3. Enter the Git repository URL: `https://github.com/CodealotBot/project-tracker.git`
4. Umbrel builds the image from `Dockerfile` and runs `docker-compose.yml`.
5. The app is exposed at `https://umbrel.local/project-tracker` (or the path Umbrel assigns).
6. `ewcodealot` has been invited as a collaborator (write access) — accept the invite at the GitHub invitations page.

Data lives in the `project-tracker-data` Docker volume, mapped to `/data` inside the
container. It survives container restarts and app updates.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `/data/projects.db` | Path to the SQLite database file |
| `GITHUB_TOKEN` | *(none)* | Optional GitHub PAT for higher API rate limits on update checks |

## License
MIT