"""Serve the web app from a notebook session (Kaggle / Colab) and publish it with a free Cloudflare quick tunnel.

    python scripts/serve_with_tunnel.py --model /kaggle/working/export --group-id 12

Prints a public https://<random>.trycloudflare.com link. The link works only while this process runs and
changes every time you start it. Models are read straight from the exported folder, no Hugging Face needed.
"""
import argparse
import os
import re
import stat
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF_URL = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="folder with ensemble.json and the model folders")
    ap.add_argument("--group-id", default="GROUP_ID")
    ap.add_argument("--port", type=int, default=7860)
    a = ap.parse_args()

    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "fastapi", "uvicorn", "python-multipart", "emoji"], check=False)
    env = dict(os.environ, MODEL_REPO=a.model, GROUP_ID=a.group_id, STANCE_SEQUENTIAL="0")
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", str(a.port)], cwd=ROOT, env=env)

    cf = "/tmp/cloudflared"
    if not os.path.exists(cf):
        urllib.request.urlretrieve(CF_URL, cf)
        os.chmod(cf, os.stat(cf).st_mode | stat.S_IEXEC)
    tunnel = subprocess.Popen([cf, "tunnel", "--no-autoupdate", "--url", f"http://localhost:{a.port}"],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    url = None
    for line in tunnel.stdout:
        m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
        if m:
            url = m.group(0)
            break
    print("\n" + "=" * 60 + f"\nPUBLIC LINK: {url}\nhealth check: {url}/health (wait until status is ready)\n" + "=" * 60, flush=True)
    try:
        server.wait()
    finally:
        tunnel.terminate(); server.terminate()


if __name__ == "__main__":
    main()
