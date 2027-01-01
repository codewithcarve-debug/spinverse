import time
import requests

RENDER_HEALTH_URL = "https://spinverse-backend.onrender.com/health"

PING_INTERVAL_SECONDS = 20

while True:
    try:
        response = requests.get(RENDER_HEALTH_URL, timeout=10)

        print(f"[KEEP-ALIVE] Status Code: {response.status_code}")
        print(f"[KEEP-ALIVE] Response: {response.text}")

        if response.ok:
            print("[KEEP-ALIVE] Render backend is active!")
        else:
            print("[KEEP-ALIVE] Backend returned an error!")

    except requests.RequestException as error:
        print(f"[KEEP-ALIVE] Request failed: {error}")

    print(f"[KEEP-ALIVE] Next health check in {PING_INTERVAL_SECONDS} seconds...\n")

    time.sleep(PING_INTERVAL_SECONDS)