import os
import subprocess
import sys

os.makedirs(os.environ.get("DJANGO_DATA_DIR", "data"), exist_ok=True)
subprocess.check_call([sys.executable, "manage.py", "migrate", "--noinput"])
os.execvp(sys.argv[1], sys.argv[1:])
