"""Bounded Railway container execution via a registered local SSH identity."""
import base64
import subprocess
from pathlib import Path

HOST = '0c7b023a-1d9c-419a-9f64-d51aefb075ad@ssh.railway.com'


def remote_python(source, timeout=60):
    payload = base64.b64encode(source.encode()).decode()
    command = 'python -c "import base64;exec(base64.b64decode(\'' + payload + '\'))"'
    return subprocess.run(
        ['ssh', '-i', str(Path.home()/'.ssh/id_ed25519_railway_mini'),
         '-o', 'ConnectTimeout=10', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
         HOST, command],
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout,
    )
