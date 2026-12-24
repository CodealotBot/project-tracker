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
- GitHub API self-updater (no git required)

## Update flow
The home page shows your current version and commit. Click **Check for update** to compare against GitHub. If a newer commit exists, a **Pull update** button appears — clicking it downloads the latest code from GitHub and overwrites local files. After pulling, **restart the Umbrel app** for changes to take effect.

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

## Deploy on Umbrel (Community App Store)

Umbrel doesn't support direct app sideloading — you add this repo as a **Community App Store**, then install the app from it.

1. On your Umbrel, go to **App Store → Community App Stores**
2. Add the store URL:
   ```
   https://github.com/CodealotBot/project-tracker.git
   ```
3. The store appears as "Codealot Apps" — install **Project Tracker** from it
4. Umbrel builds from the `Dockerfile`, runs `docker-compose.yml`, and exposes the app at `https://umbrel.local/project-tracker`
5. `ewcodealot` has been invited as a collaborator (write access) — accept the invite at the GitHub invitations page.

Data lives in the `project-tracker-data` Docker volume, mapped to `/data` inside the container. It survives container restarts and app updates.

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `/data/projects.db` | Path to the SQLite database file |
| `GITHUB_TOKEN` | *(none)* | Optional GitHub PAT for higher API rate limits on update checks |

## License
MIT