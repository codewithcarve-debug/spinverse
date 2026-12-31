
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import requests
import psutil

BASE_DIR = Path(__file__).resolve().parent
PORT = 11435
TOKEN_FILE = BASE_DIR / ".ollama_proxy_token"


def stop_old_proxy():
    for connection in psutil.net_connections(kind="inet"):
        if (
            connection.laddr
            and connection.laddr.port == PORT
            and connection.status == psutil.CONN_LISTEN
        ):
            try:
                old = psutil.Process(connection.pid)
                print(f"Stopping old proxy: PID {connection.pid}")
                old.terminate()
                old.wait(timeout=5)
            except (psutil.NoSuchProcess, psutil.TimeoutExpired):
                pass


def main():
    stop_old_proxy()
    time.sleep(2)

    # Reuse the same secret on every startup
    if TOKEN_FILE.exists():
        token = TOKEN_FILE.read_text().strip()
    else:
        token = secrets.token_urlsafe(32)
        TOKEN_FILE.write_text(token)

    if not token:
        raise RuntimeError("Proxy token file is empty.")

    os.environ["OLLAMA_PROXY_TOKEN"] = token

    print("Starting Ollama proxy...")

    process = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn",
            "ollama_proxy:app",
            "--host", "127.0.0.1",
            "--port", str(PORT)
        ],
        cwd=BASE_DIR,
        env=os.environ.copy()
    )

    try:
        for _ in range(15):
            if process.poll() is not None:
                raise RuntimeError("Proxy stopped unexpectedly.")

            try:
                response = requests.get(
                    f"http://127.0.0.1:{PORT}/api/tags",
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=3
                )
                response.raise_for_status()

                print("\nSUCCESS! Ollama proxy is working.")
                print("Models:", [
                    m["name"] for m in response.json()["models"]
                ])
                print("\nProxy running. Press CTRL+C to stop.")

                process.wait()
                return

            except requests.RequestException:
                time.sleep(1)

        raise RuntimeError("Proxy did not respond.")

    except KeyboardInterrupt:
        print("\nStopping proxy...")
    except Exception as error:
        print(f"\nERROR: {error}")
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait()


if __name__ == "__main__":
    main()
