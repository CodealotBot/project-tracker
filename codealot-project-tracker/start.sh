#!/bin/sh
set -e

pip install --no-cache-dir flask gunicorn

python3 -c '
import urllib.request, zipfile, io, shutil, os
r = urllib.request.urlopen("https://github.com/CodealotBot/project-tracker/archive/refs/heads/main.zip")
z = zipfile.ZipFile(io.BytesIO(r.read()))
z.extractall("/tmp")
src = "/tmp/project-tracker-main/codealot-project-tracker"
shutil.copy2(src + "/app.py", "/app/app.py")
shutil.copytree(src + "/templates", "/app/templates", dirs_exist_ok=True)
'

cd /app
exec gunicorn -b 0.0.0.0:5000 app:app
