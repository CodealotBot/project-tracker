#!/bin/sh
set -e

APP_CODE_DIR="/data/app-code"
GITHUB_ZIP="https://github.com/CodealotBot/project-tracker/archive/refs/heads/main.zip"

pip install --no-cache-dir flask gunicorn

# Download app code from GitHub into the persistent volume
if [ ! -f "$APP_CODE_DIR/app.py" ]; then
  mkdir -p "$APP_CODE_DIR"
  python3 -c "
import urllib.request, zipfile, io, shutil, os
r = urllib.request.urlopen(\"$GITHUB_ZIP\")
z = zipfile.ZipFile(io.BytesIO(r.read()))
z.extractall(\"/tmp\")
src = \"/tmp/project-tracker-main/codealot-project-tracker\"
shutil.copy2(src + \"/app.py\", \"$APP_CODE_DIR/app.py\")
shutil.copytree(src + \"/templates\", \"$APP_CODE_DIR/templates\", dirs_exist_ok=True)
"
fi

# Always check for a newer version on startup and update if available
python3 -c "
import urllib.request, json, zipfile, io, shutil, os
try:
    req = urllib.request.Request(\"https://api.github.com/repos/CodealotBot/project-tracker/commits/main\", headers={\"User-Agent\": \"project-tracker\"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode())
        remote_sha = data.get(\"sha\", \"\")[:7]
    local_sha = \"\"
    version_file = os.path.join(\"$APP_CODE_DIR\", \".version\")
    if os.path.exists(version_file):
        with open(version_file) as f:
            local_sha = f.read().strip()
    if remote_sha and remote_sha != local_sha:
        r = urllib.request.urlopen(\"$GITHUB_ZIP\")
        z = zipfile.ZipFile(io.BytesIO(r.read()))
        z.extractall(\"/tmp\")
        src = \"/tmp/project-tracker-main/codealot-project-tracker\"
        shutil.copy2(src + \"/app.py\", \"$APP_CODE_DIR/app.py\")
        shutil.copytree(src + \"/templates\", \"$APP_CODE_DIR/templates\", dirs_exist_ok=True)
        with open(version_file, \"w\") as f:
            f.write(remote_sha)
except Exception:
    pass
"

cd "$APP_CODE_DIR"
exec gunicorn -b 0.0.0.0:5000 app:app
