import subprocess
import sys
import os

print("🔥 DEBUG LAUNCHER STARTED", file=sys.stderr)

# Force absolute path to main.py
MAIN_PATH = os.path.join(os.getcwd(), "main.py")
print("Using main.py at:", MAIN_PATH, file=sys.stderr)

p = subprocess.Popen(
    [sys.executable, MAIN_PATH],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# Forward ALL MCP server output
for line in p.stdout:
    print("STDOUT:", line.rstrip(), file=sys.stderr)

for line in p.stderr:
    print("STDERR:", line.rstrip(), file=sys.stderr)
