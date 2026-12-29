"""Run once during the local morning, including a missed run at sign-in."""
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'daily'


def launch(now=None):
    now = now or datetime.now()
    if not 8 <= now.hour < 12:
        return
    today = now.date().isoformat()
    OUT.mkdir(exist_ok=True)
    stamp = OUT / 'opened.txt'
    if stamp.exists() and stamp.read_text().strip() == today:
        return
    page = OUT / 'index.html'
    latest = OUT / 'latest.json'
    fresh = page.exists() and latest.exists() and datetime.fromtimestamp(latest.stat().st_mtime).date() == now.date()
    if fresh and (ROOT/"local.json").exists():
        from local_ai import complete
        try:
            rows=json.loads(latest.read_text(encoding="utf8"))["rows"]
            fresh=bool(rows) and all(map(complete,rows)) and not (OUT/"pending.json").exists()
        except (OSError, ValueError, KeyError):
            fresh=False
    if not fresh:
        command = [sys.executable, str(ROOT / 'radar.py')]
        if os.environ.get('TECHRADAR_MODEL'):
            command.extend(['--model',os.environ['TECHRADAR_MODEL']])
        with (OUT / 'refresh.log').open('w',encoding='utf8') as log:
            for delay in (0, 30):
                time.sleep(delay)
                result = subprocess.run(command,cwd=ROOT,stdout=log,stderr=log,timeout=1500)
                if result.returncode == 0:
                    break
            else:
                return 1
    edge = next(Path(os.environ[k])/'Microsoft/Edge/Application/msedge.exe'
                for k in ('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA')
                if k in os.environ and (Path(os.environ[k])/'Microsoft/Edge/Application/msedge.exe').is_file())
    subprocess.Popen([str(edge),page.as_uri()])
    stamp.write_text(today)


if __name__ == '__main__':
    sys.exit(launch())
